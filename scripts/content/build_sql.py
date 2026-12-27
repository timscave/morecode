"""Builds the cases of an SQL pack's problems, and checks its problems and its lessons.

    runtime/python/bin/python3 -I -B scripts/content/build_sql.py [--check] [slug…]
    runtime/python/bin/python3 -I -B scripts/content/build_sql.py --show <slug>

Each query runs in the judge's own harness (harness_sql.py), on the Postgres of runtime/, so a case is
built and an answer read exactly as the judge does it. `content/sql-core/<slug>/cases.py` gives the
rows of the tables, and `expected` is what the problem's `reference.sql` answers. A slug may also be
a lesson's: its examples are run on the sample data of `content/sql-core/world.py`, and their results
written under them. `--check` writes nothing, and fails when a file is not what a build gives now.
`--show` prints the first cases of a problem, to be read against its statement.

What is refused, and why, is in docs/architecture/content.md ("The SQL pack").
"""

import argparse
import importlib.util
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import common

PACK = common.ROOT / "packs/sql-core"
RECIPES = common.RECIPES / "sql-core"
HARNESS = common.ROOT / "crates/morecode-judge/src/harness/harness_sql.py"
POSTGRES = common.ROOT / "runtime/postgres"

SEEDS = ("", "another order")  # the judge's own, and one more
MIN_CASES, MAX_CASES = 10, 15
MIN_WRONG = 3
MAX_EXAMPLE_ROWS = 8  # in a table of a case that the statement shows
# The machine has other work: each run is a Postgres of its own.
AT_ONCE = 4


class SqlError(Exception):
    """A query that is wrong itself, before any case."""


# ---- Running a query ----


def run(tables: list, cases: list, query: str, seed: str = "") -> list:
    """What `query` answers on each case: `{"columns", "rows"}`, or the message of its error."""
    with tempfile.TemporaryDirectory(prefix="build-sql-") as name:
        here = Path(name)
        shutil.copyfile(HARNESS, here / "harness.py")
        (here / "solution.sql").write_text(query, encoding="utf-8")
        (here / "tables.json").write_text(json.dumps(tables), encoding="utf-8")
        (here / "cases.json").write_text(json.dumps(cases), encoding="utf-8")
        environment = common.pinned_env() | {"MORECODE_SQL_SEED": seed}
        done = subprocess.run(
            ["/bin/sh", "-c", 'exec "$@" 3>results.jsonl', "sh", sys.executable]
            + ["-I", "-B", "-X", "utf8=1", "harness.py", str(POSTGRES)],
            cwd=here,
            env=environment,
            capture_output=True,
            text=True,
            timeout=120,
        )
        if done.returncode:
            raise SystemExit(f"the harness failed ({done.returncode}): {done.stderr}")
        lines = [json.loads(line) for line in (here / "results.jsonl").read_text().splitlines()]
    if lines and lines[0]["case"] is None:
        error = lines[0]
        raise SqlError(f"line {error['line']}: {error['message']}")
    return [line["output"] if line["status"] == "ok" else line["message"] for line in lines]


# ---- Comparing answers, as crates/morecode-judge/src/check/rows.rs does ----


def comparable(value):
    """A value as it is compared: a number by its size, a timestamp at midnight as its date."""
    if value is None or isinstance(value, bool):
        return (type(value).__name__, value)
    if isinstance(value, float):
        return ("number", Decimal(f"{value:.9g}"))
    if isinstance(value, int) or re.fullmatch(r"-?\d+(\.\d+)?", value):
        return ("number", Decimal(value))
    return ("text", value.removesuffix(" 00:00:00") if re.match(r"\d{4}-", value) else value)


def same(expected: dict, got, ordered: bool) -> bool:
    if isinstance(got, str) or sorted(expected["columns"]) != sorted(got["columns"]):
        return False
    places = [got["columns"].index(name) for name in expected["columns"]]
    wanted = [tuple(map(comparable, row)) for row in expected["rows"]]
    rows = [tuple(comparable(row[at]) for at in places) for row in got["rows"]]
    if any(isinstance(value, float) for row in expected["rows"] + got["rows"] for value in row):
        wanted, rows = ([tuple(map(rounded, row)) for row in side] for side in (wanted, rows))
    return wanted == rows if ordered else Counter(wanted) == Counter(rows)


def tidy(answer: dict) -> dict:
    """An answer whose order does not count, sorted: the statement shows it as an example."""

    def place(row):
        found = [(value is None, *comparable(value)) for value in row]
        return [(null, kind, 0 if null else inner) for null, kind, inner in found]

    return answer | {"rows": sorted(answer["rows"], key=place)}


def rounded(value):
    kind, inner = value
    return (kind, Decimal(f"{inner:.8g}")) if kind == "number" else value


# ---- A problem ----


@dataclass
class Problem:
    slug: str
    meta: dict
    files: dict  # name to text

    @property
    def dir(self) -> Path:
        return PACK / "problems" / self.slug

    @property
    def tables(self) -> list:
        return [
            {
                "name": table["name"],
                "columns": [[column["name"], column["type"]] for column in table["columns"]],
                "key": table.get("key", []),
            }
            for table in self.meta["sql"]["tables"]
        ]

    @property
    def ordered(self) -> bool:
        return self.meta["sql"].get("ordered", False)


def load(slug: str) -> Problem:
    folder = PACK / "problems" / slug
    names = ("problem.md", "hints.md", "solution.md", "reference.sql", "starter.sql")
    files = {name: (folder / name).read_text(encoding="utf-8") for name in names}
    return Problem(slug, tomllib.loads((folder / "meta.toml").read_text(encoding="utf-8")), files)


def module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    found = importlib.util.module_from_spec(spec)
    sys.modules[name] = found
    spec.loader.exec_module(found)
    return found


def world():
    return sys.modules.get("world") or module(RECIPES / "world.py", "world")


def plain(value, kind: str):
    """A value of a recipe as a case holds it."""
    if value is None or isinstance(value, (bool, int)) and not kind.startswith("numeric"):
        return value
    if kind.startswith("numeric"):
        scale = re.search(r",\s*(\d+)\)", kind)
        amount = Decimal(str(value))
        return str(round(amount, int(scale[1])) if scale else amount)
    if kind == "timestamp":
        text = str(value)
        return text if len(text) > 10 else f"{text} 00:00:00"
    return value if isinstance(value, float) else str(value)


def cases_of(problem: Problem) -> list:
    """The rows of each table, in the order of `meta.toml`, for each case of the recipe."""
    world()
    recipe = module(RECIPES / problem.slug / "cases.py", f"cases_{problem.slug.replace('-', '_')}")
    rng = random.Random(problem.slug)
    found = [*recipe.EXAMPLES, *getattr(recipe, "CASES", []), *recipe.generate(rng)]
    names = [table["name"] for table in problem.tables]
    cases = []
    for number, case in enumerate(found, 1):
        if unknown := set(case) - set(names):
            raise ValueError(f"case {number}: the problem has no table {sorted(unknown)}")
        rows = []
        for table in problem.tables:
            kinds = [kind for _, kind in table["columns"]]
            held = [list(row) for row in case.get(table["name"], [])]
            if any(len(row) != len(kinds) for row in held):
                raise ValueError(f"case {number}: a row of {table['name']} is not {len(kinds)} long")
            rows.append([[plain(v, k) for v, k in zip(row, kinds, strict=True)] for row in held])
        cases.append(rows)
    return cases


def broken_rules(problem: Problem, cases: list) -> list[str]:
    """What the schema of world.py says and the cases do not keep to."""
    errors, schema = [], world().TABLES
    for table in problem.tables:
        known = schema.get(table["name"])
        if known is None:
            errors.append(f"`{table['name']}` is not a table of world.py")
            continue
        columns = dict(table["columns"])
        shared = [[name, kind] for name, kind in known["columns"].items() if name in columns]
        if shared != table["columns"]:
            errors.append(f"the columns of `{table['name']}` are not world.py's, in its order")
        if table["key"] != known["key"]:
            errors.append(f"the key of `{table['name']}` is not world.py's, {known['key']}")
    if errors:
        return errors
    at = {table["name"]: i for i, table in enumerate(problem.tables)}
    for number, case in enumerate(cases, 1):
        for table, rows in zip(problem.tables, case, strict=True):
            known, names = schema[table["name"]], [name for name, _ in table["columns"]]
            keys = [tuple(row[names.index(name)] for name in table["key"]) for row in rows]
            if len(set(keys)) < len(keys):
                errors.append(f"case {number}: `{table['name']}` has a key twice")
            for i, name in enumerate(names):
                values = {row[i] for row in rows}
                if None in values and name not in known["nullable"]:
                    errors.append(f"case {number}: `{table['name']}.{name}` is NULL")
                target = known["refs"].get(name)
                if target in at:
                    if missing := values - {None} - {row[0] for row in case[at[target]]}:
                        errors.append(
                            f"case {number}: `{table['name']}.{name}` has {sorted(missing)[:3]}, "
                            f"which `{target}` has not"
                        )
    if not any(not rows for case in cases for rows in case):
        errors.append("no case has an empty table")
    if not MIN_CASES <= len(cases) <= MAX_CASES:
        errors.append(f"{len(cases)} cases: {MIN_CASES} to {MAX_CASES} are wanted")
    if len({json.dumps(case) for case in cases}) < len(cases):
        errors.append("two cases are the same")
    return errors


# How a statement asks for an order, in the words the statements use.
ORDER = re.compile(r"\bOrder\s+the\s+rows\b|\bin\s+(alphabetical|the)\s+order\b")
TODAY = re.compile(r"\b(now|clock_timestamp|statement_timestamp)\s*\(|\bcurrent_|\blocaltime|\brandom\s*\(", re.IGNORECASE)


def statement_errors(problem: Problem, columns: list[str]) -> list[str]:
    errors, statement = [], problem.files["problem.md"]
    for name in columns:
        if f"`{name}`" not in statement:
            errors.append(f"problem.md does not name the column `{name}` of the answer")
    for table in problem.tables:
        if f"`{table['name']}`" not in statement:
            errors.append(f"problem.md does not name the table `{table['name']}`")
    if bool(ORDER.search(statement)) != problem.ordered:
        errors.append("`ordered` in meta.toml and the order problem.md asks for differ")
    if any(line and not line.startswith("--") for line in problem.files["starter.sql"].splitlines()):
        errors.append("starter.sql has more than comments")
    if TODAY.search(problem.files["reference.sql"]):
        errors.append("reference.sql depends on today, or on chance")
    return errors


def blocks(markdown: str, info: str) -> list[str]:
    return re.findall(rf"^```{re.escape(info)}\n(.*?)^```$", markdown, re.DOTALL | re.MULTILINE)


def written(case: list, expected: dict) -> str:
    """A case file: a row to a line, so a change shows where it is."""

    def rows(found: list, indent: str) -> str:
        if not found:
            return "[]"
        lines = ",\n".join(f"{indent}  {json.dumps(row, ensure_ascii=False)}" for row in found)
        return f"[\n{lines}\n{indent}]"

    args = ",\n".join(f"    {rows(found, '    ')}" for found in case)
    names = json.dumps(expected["columns"], ensure_ascii=False)
    return (
        f'{{\n  "args": [\n{args}\n  ],\n  "expected": {{\n    "columns": {names},\n'
        f'    "rows": {rows(expected["rows"], "    ")}\n  }}\n}}\n'
    )


def build(slug: str) -> tuple[dict[Path, str], list[str]]:
    """The files of a problem's cases, and everything wrong with the problem."""
    problem = load(slug)
    cases = cases_of(problem)
    if errors := broken_rules(problem, cases):
        return {}, errors
    reference = problem.files["reference.sql"]
    try:
        answers, again = (run(problem.tables, cases, reference, seed) for seed in SEEDS)
    except SqlError as error:
        return {}, [f"reference.sql: {error}"]
    for number, answer in enumerate(answers, 1):
        if isinstance(answer, str):
            errors.append(f"reference.sql: case {number}: {answer}")
    if errors:
        return {}, errors
    for number, (answer, other) in enumerate(zip(answers, again, strict=True), 1):
        if not same(answer, other, problem.ordered):
            errors.append(f"case {number} has two right answers: the order of the rows changes it")
    for number in problem.meta.get("examples", [1, 2, 3]):
        if not answers[number - 1]["rows"]:
            errors.append(f"case {number} is an example and its answer is empty")
        if any(len(rows) > MAX_EXAMPLE_ROWS for rows in cases[number - 1]):
            errors.append(f"case {number} is an example and has over {MAX_EXAMPLE_ROWS} rows")
    errors += statement_errors(problem, answers[0]["columns"])

    def refused(query: str) -> list[int]:
        got = run(problem.tables, cases, query)
        got += ["not run"] * (len(cases) - len(got))
        pairs = enumerate(zip(answers, got, strict=True), 1)
        return [number for number, (want, have) in pairs if not same(want, have, problem.ordered)]

    for number, query in enumerate(blocks(problem.files["solution.md"], "sql"), 1):
        try:
            if failed := refused(query):
                errors.append(f"solution.md: query {number} is wrong on the cases {failed}")
        except SqlError as error:
            errors.append(f"solution.md: query {number}: {error}")
    wrong = sorted((RECIPES / slug / "wrong").glob("*.sql"))
    if len(wrong) < MIN_WRONG:
        errors.append(f"{len(wrong)} wrong queries: at least {MIN_WRONG} are wanted")
    for path in wrong:
        try:
            if not refused(path.read_text(encoding="utf-8")):
                errors.append(f"wrong/{path.name} is accepted: no case tells it from a right answer")
        except SqlError as error:
            errors.append(f"wrong/{path.name} does not run, so it tests nothing: {error}")

    files = {
        problem.dir / "tests" / f"{number:03}.json": written(case, answer if problem.ordered else tidy(answer))
        for number, (case, answer) in enumerate(zip(cases, answers, strict=True), 1)
    }
    return files, errors


# ---- A lesson ----

PARAGRAPH = 280  # as in the lessons of Algorithms: about three lines on a laptop

EXAMPLE = re.compile(r"(^```sql example\n(.*?)^```\n)(\n(?:\|[^\n]*\n)+)?", re.DOTALL | re.MULTILINE)


def shown(value) -> str:
    if value is None:
        return "NULL"
    return str(value).lower() if isinstance(value, bool) else str(value)


def as_table(answer: dict) -> str:
    """An answer as a Markdown table."""

    def line(cells) -> str:
        return "| " + " | ".join(cell.replace("|", "\\|") for cell in cells) + " |\n"

    rows = "".join(line(map(shown, row)) for row in answer["rows"])
    head = answer["columns"]
    return line(head) + "|" + "---|" * len(head) + "\n" + rows


def sample() -> tuple[list, list]:
    """The tables of world.py with its sample rows, as the harness takes them."""
    tables, rows = [], []
    for name, table in world().TABLES.items():
        columns = [[column, kind] for column, kind in table["columns"].items()]
        tables.append({"name": name, "columns": columns, "key": table["key"]})
        kinds = list(table["columns"].values())
        rows.append(
            [
                [plain(v, k) for v, k in zip(row, kinds, strict=True)]
                for row in world().SAMPLE[name]
            ]
        )
    return tables, rows


def lesson(slug: str) -> tuple[dict[Path, str], list[str]]:
    """A lesson with the result of each `sql example` under it. Its other `sql` blocks run too; a
    `sql fragment` is a piece of a query, and does not."""
    path, errors = PACK / "wiki" / f"{slug}.md", []
    text = path.read_text(encoding="utf-8")
    tables, rows = sample()

    def answer(query: str, seed: str = ""):
        try:
            (found,) = run(tables, [rows], query, seed)
        except SqlError as error:
            found = str(error)
        if isinstance(found, str):
            errors.append(f"{found}\n{query}")
            return None
        return found

    def example(match: re.Match) -> str:
        found = answer(match[2])
        if found is None:
            return match[0]
        # The page shows the rows in one order: ask for it, or a reader's own run may differ.
        if found["rows"] != (answer(match[2], SEEDS[1]) or found)["rows"]:
            errors.append(f"the example has no one order:\n{match[2]}")
        return f"{match[1]}\n{as_table(found)}"

    front, body = text.split("\n+++\n", 1)
    if "\noverview = " not in front and "](visuals/" not in body:
        errors.append("has no visual")
    for paragraph in re.sub(r"^```.*?^```$", "", body, flags=re.DOTALL | re.MULTILINE).split("\n\n"):
        paragraph = paragraph.strip()
        if len(paragraph) > PARAGRAPH and paragraph[0] not in "#>!-|" and paragraph[:2] != "1.":
            errors.append(f"a paragraph is over {PARAGRAPH} characters: {paragraph}")
    text = EXAMPLE.sub(example, text)
    for query in blocks(text, "sql"):
        answer(query)
    return {path: text}, errors


# ---- The command ----


def stale(files: dict[Path, str], folder: Path | None) -> list[str]:
    """What is on disk and is not what the build gives."""
    found = []
    for path, text in files.items():
        if not path.is_file():
            found.append(f"{path.name} is missing")
        elif path.read_text(encoding="utf-8") != text:
            found.append(f"{path.name} is not what its source gives now")
    if folder and folder.is_dir():
        found += [f"{path.name} is left over" for path in folder.iterdir() if path not in files]
    return found


def work(slug: str, check: bool) -> list[str]:
    is_problem = (PACK / "problems" / slug).is_dir()
    try:
        files, errors = build(slug) if is_problem else lesson(slug)
    except (OSError, ValueError, KeyError, AttributeError) as error:
        return [f"{type(error).__name__}: {error}"]
    folder = PACK / "problems" / slug / "tests" if is_problem else None
    if check:
        return errors + stale(files, folder)
    if files:
        if folder:
            folder.mkdir(exist_ok=True)
            for path in set(folder.iterdir()) - set(files):
                path.unlink()
        for path, text in files.items():
            path.write_text(text, encoding="utf-8")
    return errors


def show(slug: str):
    """The hand-written cases with their answers, to be read against the statement."""
    problem = load(slug)
    print(problem.files["problem.md"])
    for path in sorted((problem.dir / "tests").iterdir())[:3]:
        case = json.loads(path.read_text(encoding="utf-8"))
        print(f"---- {path.name}")
        for table, rows in zip(problem.tables, case["args"], strict=True):
            print(f"{table['name']}\n{as_table({'columns': [n for n, _ in table['columns']], 'rows': rows})}")
        print(f"=> the answer\n{as_table(case['expected'])}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("slugs", nargs="*", help="problems and lessons; every one when left out")
    parser.add_argument("--check", action="store_true", help="write nothing; fail on a difference")
    parser.add_argument("--show", action="store_true", help="print the first cases of a problem")
    options = parser.parse_args()
    if options.show:
        for slug in options.slugs:
            show(slug)
        return
    if not (POSTGRES / "bin/postgres").is_file():
        raise SystemExit("no bundled Postgres; run scripts/fetch-runtime.sh")
    problems = sorted(path.name for path in (PACK / "problems").iterdir() if path.is_dir())
    lessons = sorted(path.stem for path in (PACK / "wiki").glob("*.md"))
    slugs = options.slugs or problems + lessons
    if unknown := set(slugs) - set(problems) - set(lessons):
        raise SystemExit(f"neither a problem nor a lesson of the pack: {', '.join(sorted(unknown))}")
    world()
    failed = False
    with ThreadPoolExecutor(AT_ONCE) as pool:
        for slug, errors in zip(slugs, pool.map(lambda s: work(s, options.check), slugs), strict=True):
            failed = failed or bool(errors)
            for error in errors:
                print(f"{slug}: {error}", file=sys.stderr)
    if not options.slugs:
        pages = [(PACK / "wiki" / f"{slug}.md").read_text(encoding="utf-8") for slug in lessons]
        for slug in problems:
            if not any(f'"{slug}"' in page.split("\n+++\n", 1)[0] for page in pages):
                print(f"{slug}: no lesson lists it in its `problems`", file=sys.stderr)
                failed = True
    if failed:
        raise SystemExit(1)
    print(f"{len(slugs)} {'checked' if options.check else 'built'}.")


if __name__ == "__main__":
    main()
