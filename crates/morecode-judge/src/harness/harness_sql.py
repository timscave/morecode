"""MoreCode's SQL harness: runs one query on each case's tables, on a Postgres of its own.

usage: harness.py <directory of the bundled Postgres>

The working directory holds tables.json ([{"name", "columns": [[name, type], ...], "key": [...]}]),
cases.json ([[rows of table 1, rows of table 2, ...], ...]) and solution.sql. It writes the same lines
to file descriptor 3 as the Python harness (docs/architecture/judge.md, "The fd 3 protocol"), and
exits with 70 when it is itself what failed: the query cannot make it exit with anything.

With no case it only checks the query, which is how the editor finds errors.
"""

import ctypes
import json
import os
import random
import subprocess
import sys
import tarfile
import time

# Past either, the query is stopped: a join without its condition would fill the memory.
MAX_ROWS = 10_000
MAX_BYTES = 1 << 20
CHUNK = 500
# From this many rows on, the planner is told what a table holds, as autovacuum would have done.
ANALYZE_FROM = 1_000
STARTS_WITHIN = 20  # seconds

BOOL, FLOATS = 16, {700, 701}
INTEGERS = {20, 21, 23}

OK, BAD = 0, 1  # PQstatus
IDLE, UNKNOWN = 0, 4  # PQtransactionStatus
TUPLES_OK, SINGLE_TUPLE, TUPLES_CHUNK = 2, 9, 12  # PQresultStatus


class Postgres:
    """The server, and one connection to it as the ordinary user `student`."""

    def __init__(self, home):
        here = os.getcwd()
        data = os.path.join(here, "database")
        os.mkdir(data, 0o700)
        with tarfile.open(os.path.join(home, "database.tar")) as archive:
            archive.extractall(data, filter="fully_trusted")
        os.chmod(data, 0o700)
        self.log = os.path.join(here, "postgres.log")
        with open(self.log, "w") as log:
            self.server = subprocess.Popen(
                [os.path.join(home, "bin/postgres"), "-D", data, "-k", "."],
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=log,
            )
        self.pq = load_libpq(os.path.join(home, "lib/libpq.so.5"))
        self.connection = self.connect()
        forget_segment(data)
        self.quiet = NOTICE(lambda _, __: None)
        self.pq.PQsetNoticeProcessor(self.connection, self.quiet, None)

    def connect(self):
        # The socket is in the database's directory. A socket's path has at most 107 bytes, which a
        # run folder's may pass, so it is named from the working directory.
        target = b"host=/proc/self/cwd/database user=student dbname=practice"
        deadline = time.monotonic() + STARTS_WITHIN
        while True:
            connection = ctypes.c_void_p(self.pq.PQconnectdb(target))
            if self.pq.PQstatus(connection) == OK:
                return connection
            why = (self.pq.PQerrorMessage(connection) or b"").decode(errors="replace")
            self.pq.PQfinish(connection)
            if self.server.poll() is not None or time.monotonic() > deadline:
                with open(self.log, errors="replace") as log:
                    fail(f"Postgres did not start: {why}\n{log.read()[-4000:]}")
            time.sleep(0.002)

    def own(self, sql, *params):
        """Runs the harness's own statement; an SqlError when it fails."""
        values = (ctypes.c_char_p * len(params))(*[p.encode() for p in params])
        result = ctypes.c_void_p(
            self.pq.PQexecParams(
                self.connection, sql.encode(), len(params), None, values, None, None, 0
            )
        )
        error = self.error(result)
        self.pq.PQclear(result)
        if error:
            raise error
        self.check_alive()

    def check_alive(self):
        if self.pq.PQstatus(self.connection) == BAD:
            why = (self.pq.PQerrorMessage(self.connection) or b"").decode(errors="replace")
            with open(self.log, errors="replace") as log:
                fail(f"Postgres stopped: {why}\n{log.read()[-4000:]}")

    def error(self, result):
        """The error in `result`, or None."""

        def field(code):
            text = self.pq.PQresultErrorField(result, ord(code))
            return text.decode(errors="replace") if text else ""

        if not field("C"):
            return None
        return SqlError(field("C"), field("M"), field("D"), field("H"), int(field("P") or 0))

    def prepare(self, query):
        """Checks `query` against the tables without running it."""
        pq = self.pq
        result = ctypes.c_void_p(pq.PQprepare(self.connection, b"", query.encode(), 0, None))
        error = self.error(result)
        pq.PQclear(result)
        self.check_alive()
        if error:
            if error.state == "42601" and "multiple commands" in error.message:
                raise SqlError("42601", "write one statement: this has more than one", "", "", 0)
            raise error
        described = ctypes.c_void_p(pq.PQdescribePrepared(self.connection, b""))
        columns, parameters = pq.PQnfields(described), pq.PQnparams(described)
        pq.PQclear(described)
        if parameters:
            raise SqlError("42P02", "the query has a parameter ($1), which nothing fills", "", "", 0)
        if not columns:
            raise SqlError("42601", "the query returns no rows: write a SELECT", "", "", 0)

    def query(self, sql):
        """Runs the user's statement: its output, or an SqlError. And how long it took."""
        pq, connection = self.pq, self.connection
        start = time.perf_counter_ns()
        output, error = {"columns": [], "rows": []}, None
        if pq.PQsendQueryParams(connection, sql.encode(), 0, None, None, None, None, 0) != 1:
            self.check_alive()
            fail("the query could not be sent")
        pq.PQsetChunkedRowsMode(connection, CHUNK)
        size, kinds = 0, None
        while True:
            result = ctypes.c_void_p(pq.PQgetResult(connection))
            if not result.value:
                break
            if pq.PQresultStatus(result) in (TUPLES_OK, SINGLE_TUPLE, TUPLES_CHUNK):
                if kinds is None:
                    kinds = [pq.PQftype(result, j) for j in range(pq.PQnfields(result))]
                    output["columns"] = [
                        pq.PQfname(result, j).decode() for j in range(len(kinds))
                    ]
                if error is None:
                    size += self.rows(result, kinds, output["rows"])
                    if len(output["rows"]) > MAX_ROWS or size > MAX_BYTES:
                        error = SqlError(
                            "54000",
                            f"the query returns too much: more than {MAX_ROWS:,} rows or 1 MB",
                            "",
                            "A join without its condition gives every pair of rows.",
                            0,
                        )
                        self.cancel()
            elif error is None:
                error = self.error(result)
            pq.PQclear(result)
        elapsed = time.perf_counter_ns() - start
        if pq.PQstatus(connection) == BAD:
            # Not the harness's failure: a query may end its own session, or use up the memory.
            why = (pq.PQerrorMessage(connection) or b"").decode(errors="replace").strip()
            why = why.split("\n")[0].removeprefix("FATAL:").strip()
            error = SqlError("57P01", f"the query ended its own session: {why}", "", "", 0)
        return output, error, elapsed

    def rows(self, result, kinds, into):
        """Adds the rows of `result` to `into`; how many bytes of text they are."""
        pq, size = self.pq, 0
        for i in range(pq.PQntuples(result)):
            row = []
            for j, kind in enumerate(kinds):
                if pq.PQgetisnull(result, i, j):
                    row.append(None)
                    continue
                text = pq.PQgetvalue(result, i, j).decode()
                size += len(text)
                row.append(value(text, kind))
            into.append(row)
        return size

    def cancel(self):
        cancel = ctypes.c_void_p(self.pq.PQgetCancel(self.connection))
        self.pq.PQcancel(cancel, ctypes.create_string_buffer(256), 256)
        self.pq.PQfreeCancel(cancel)

    def stop(self):
        self.pq.PQfinish(self.connection)
        self.server.kill()  # nothing is kept
        self.server.wait()


class SqlError(Exception):
    def __init__(self, state, message, detail, hint, position):
        super().__init__(message)
        self.state, self.message, self.detail = state, message, detail
        self.hint, self.position = hint, position

    def place(self, query):
        """The line and column of the error, from 1, and that line; None where it has none."""
        if not 0 < self.position <= len(query) + 1:
            return None, None, None
        before = query[: self.position - 1]
        line = before.count("\n") + 1
        column = self.position - 1 - (before.rfind("\n") + 1) + 1
        lines = query.split("\n")
        return line, column, lines[line - 1].rstrip("\r")

    def explain(self, query):
        """What psql would print."""
        said = [f"ERROR: {self.message}"]
        line, column, text = self.place(query)
        if line:
            prefix = f"LINE {line}: "
            said += [prefix + text, " " * (len(prefix) + column - 1) + "^"]
        if self.detail:
            said.append(f"DETAIL: {self.detail}")
        if self.hint:
            said.append(f"HINT: {self.hint}")
        return "\n".join(said)

    def kind(self):
        # What the judge reads as its memory limit, as when Python runs out of it.
        return "MemoryError" if self.state == "53200" else "SQL error"


NOTICE = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_char_p)


def load_libpq(path):
    pq = ctypes.CDLL(path)
    pointer, text = ctypes.c_void_p, ctypes.c_char_p
    returns = {
        "PQconnectdb": pointer,
        "PQexecParams": pointer,
        "PQprepare": pointer,
        "PQdescribePrepared": pointer,
        "PQgetResult": pointer,
        "PQgetCancel": pointer,
        "PQsetNoticeProcessor": pointer,
        "PQgetvalue": text,
        "PQfname": text,
        "PQresultErrorField": text,
        "PQerrorMessage": text,
        "PQftype": ctypes.c_uint,
    }
    for name, kind in returns.items():
        getattr(pq, name).restype = kind
    return pq


def forget_segment(data):
    """Has the kernel free Postgres's System V segment with its last process, however that ends.

    A killed server leaves it behind, and in a container every run would leave one more.
    """
    try:
        with open(os.path.join(data, "postmaster.pid")) as file:
            segment = int(file.read().split("\n")[6].split()[1])
        ctypes.CDLL(None).shmctl(segment, 0, None)  # 0 is IPC_RMID
    except (OSError, IndexError, ValueError):
        pass  # it is only tidiness


def value(text, kind):
    """A value as JSON: numbers as numbers where nothing is lost, everything else as Postgres writes it."""
    if kind in INTEGERS:
        return int(text)
    if kind == BOOL:
        return text == "t"
    if kind in FLOATS:
        if text in ("NaN", "Infinity", "-Infinity"):
            return {"float": text}
        return float(text)
    return text


def quoted(name):
    return '"' + name.replace('"', '""') + '"'


def create(postgres, tables):
    for table in tables:
        parts = [f"{quoted(name)} {kind}" for name, kind in table["columns"]]
        if table["key"]:
            parts.append(f"primary key ({', '.join(map(quoted, table['key']))})")
        postgres.own(f"create table {quoted(table['name'])} ({', '.join(parts)})")


def fill(postgres, tables, case, shuffle):
    """Inserts the case's rows, shuffled: an answer that needs ORDER BY must not pass without it."""
    for table, rows in zip(tables, case, strict=True):
        if not rows:
            continue
        name = quoted(table["name"])
        names = [column for column, _ in table["columns"]]
        rows = [dict(zip(names, row, strict=True)) for row in rows]
        shuffle.shuffle(rows)
        try:
            postgres.own(
                f"insert into {name} select * from json_populate_recordset(null::{name}, $1::json)",
                json.dumps(rows),
            )
        except SqlError as error:
            error.message = f"the case's rows do not fit the table {table['name']}: {error.message}"
            error.position = 0
            raise
        if len(rows) >= ANALYZE_FROM:
            postgres.own(f"analyze {name}")


def fail(why):
    sys.stderr.write(why + "\n")
    sys.stderr.flush()
    os._exit(70)


def read(name):
    with open(name, encoding="utf-8", newline="") as file:
        return file.read()


def main():
    results = os.fdopen(os.dup(3), "w", encoding="utf-8")  # not inherited: Postgres never has it
    os.close(3)

    def write(**line):
        results.write(json.dumps(line, allow_nan=False) + "\n")
        results.flush()

    tables, cases = json.loads(read("tables.json")), json.loads(read("cases.json"))
    query = read("solution.sql").removeprefix("\ufeff")
    if "\0" in query:
        query = query.replace("\0", "\ufffd")  # C strings end at one
    postgres = Postgres(sys.argv[1])
    create(postgres, tables)
    try:
        postgres.prepare(query)
    except SqlError as error:
        line, column, text = error.place(query)
        said = error.message + (f" ({error.hint})" if error.hint else "")
        write(
            case=None,
            status="syntax_error",
            type="SQL error",
            line=line,
            column=column,
            message=said,
            text=text,
        )
        postgres.stop()
        return

    for index, case in enumerate(cases):
        # The same shuffle each time, whichever cases run with it. MORECODE_SQL_SEED gives another:
        # scripts/content/build_sql.py looks for a reference whose answer depends on the order.
        shuffle = random.Random(os.environ.get("MORECODE_SQL_SEED", "") + json.dumps(case))
        said = {"stdout": "", "stdout_truncated": False, "stderr": "", "stderr_truncated": False}
        output, elapsed, over = None, 0, False
        postgres.own("begin")
        try:
            fill(postgres, tables, case, shuffle)
            output, error, elapsed = postgres.query(query)
            if postgres.pq.PQtransactionStatus(postgres.connection) in (IDLE, UNKNOWN):
                # The next cases would find this one's rows: they are not run.
                over = True
                error = error or SqlError("2D000", "the query ended its transaction", "", "", 0)
        except SqlError as problem:
            error = problem
        if error:
            write(
                case=index,
                status="exception",
                type=error.kind(),
                message=error.message,
                traceback=error.explain(query),
                time_ns=elapsed,
                **said,
            )
        else:
            write(case=index, status="ok", output=output, time_ns=elapsed, **said)
        if over:
            break
        postgres.own("rollback")
        postgres.own("discard all")
    postgres.stop()


try:
    main()
except Exception:
    import traceback

    fail(traceback.format_exc())
os._exit(0)
