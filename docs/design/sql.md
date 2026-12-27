# SQL: the fifth subject (draft)

Status: the engine is being built on `feat/sql-engine`, the content on `feat/sql-content`. When both
land, the decisions go to [`plan.md`](../plan.md) and the rest to the architecture files.

SQL is practised as Python is: a list of problems, an editor, Run and Submit, history, reviews and a
learning path. The engine is PostgreSQL itself. It is a subject of its own with Learn and Problems,
like Algorithms.

## Decisions

| ID | Decision |
|---|---|
| Q1 | The engine is PostgreSQL 19, built by us from the official source and bundled like Python and ruff. No other database, and no emulation. |
| Q2 | Every run starts a Postgres of its own inside the judge's sandbox and throws it away. Nothing is shared between runs, and no database server stays running. |
| Q3 | An answer is one statement that returns rows. Problems that change data (`UPDATE`, `DELETE`) and schema design come later. |
| Q4 | Rows are compared, not text. Row order counts only when the problem says so. Column names must match; their order is free. |
| Q5 | SQL is judged on being right. It has a time limit, but no comparison with the reference's speed or memory (D7). |
| Q6 | The editor's errors come from Postgres, which checks the query against the problem's own tables. |
| Q7 | SQL has lessons and problems, as Algorithms does. It has no decks or quizzes at first. |
| Q8 | Problems, tables, stories and statements are our own. The skills and their order follow [PostgreSQL Exercises](https://pgexercises.com) (BSD-2-Clause, Alisdair Owens), credited in the pack's `NOTICE` and in the README's "Inspirations and thanks". |
| Q9 | Everything ships together in 0.12.0; nightlies get each part as it lands. |

## What was tried

Prototypes on the maintainer's laptop, 2026-12-27, in a bubblewrap box with the judge's isolation, on
one core. The judge itself has since run them in its full sandbox: a Run of 2 cases or a Submit of 11
takes about 0.2 s in the app.

| Question | Answer |
|---|---|
| Can we build it small? | Yes. PostgreSQL 19.0 built on Ubuntu 22.04 needs only libc, at most glibc 2.35. About 33 MB on disk with its ready-made database, 5 MB compressed. The .deb is 160 MB today. |
| How long is a run? | 130 to 170 ms for 15 small cases, start and stop included. Python's empty run is about 30 ms. |
| How long is a check of the code? | About 100 ms. |
| A large case? | 100,000 rows load and are queried in under a second. |
| Can a query cheat? | It cannot become an administrator, read files or run programs. The result channel is closed before Postgres starts. A lone `COMMIT` works, and is detected. |
| Is a missing `ORDER BY` caught? | Yes, when the judge shuffles the rows it inserts. |
| Does `sqlformat` (Rust) format it? | Not safely: it turned `E'\n'` into `E' \ n '`. See "Format". |

Not tried yet: the Docker image, AppArmor on Ubuntu 24.04, and ARM.

## A problem

The pack's `pack.toml` says `subject = "sql"`. Such a pack holds SQL problems only, and no other pack
may hold one: a list, a draft and a review know a problem's language by its subject.

The same directory as today, with `reference.sql` and `starter.sql` instead of the `.py` files, and
no `check.py`. `[sql]` in `meta.toml` is what makes it an SQL problem; it then has no `[signature]`,
`[design]`, `[round_trip]` or `[checker]`.

```toml
# meta.toml
title = "Top Salaries"
difficulty = "Medium"
topics = ["Window functions"]

[sql]
ordered = true              # the statement asks for an order, and it is checked; false when left out

[[sql.tables]]
name = "employees"
key = ["id"]                # the primary key; may be left out
columns = [
  { name = "id", type = "integer" },
  { name = "name", type = "text" },
  { name = "department_id", type = "integer" },
  { name = "salary", type = "numeric(10,2)" },
]

[[sql.tables]]
name = "departments"
key = ["id"]
columns = [{ name = "id", type = "integer" }, { name = "name", type = "text" }]
```

A name is lowercase letters, digits and `_`. A type is one of `smallint`, `integer`, `bigint`,
`numeric`, `numeric(p,s)`, `double precision`, `text`, `boolean`, `date`, `timestamp`, `timestamptz`,
`time` and `interval`.

```json
{
  "args": [[[1, "Ana", 1, "5200.00"], [2, "Bo", null, null]], [[1, "Sales"]]],
  "expected": { "columns": ["department", "name"], "rows": [["Sales", "Ana"]] }
}
```

`args` has each table's rows, in the order of `[[sql.tables]]`; a row has a value per column. An
integer and a `double precision` are JSON numbers, a `numeric` is a string (`"5200.00"`), a boolean
and `null` are themselves, and everything else is the text Postgres prints (`"2026-03-01"`,
`"2026-03-01 09:30:00"`). `expected` is what the harness writes for the reference; its column names
are all different.

`starter.sql` holds only comments, such as `-- Write your query here.`, so that a query nobody has
begun shows no error. The example problem is
`crates/morecode-judge/tests/fixtures/sql-example/problems/top-salaries/`.

**A table is a parameter.** `args` keeps one value per parameter, here the rows of each table. So
custom cases, "Keep as test case", history and the events of a run keep their shape. The store needs
no migration either: drafts and submissions already record a language.

**Running a query from a script** (`crates/morecode-judge/src/harness/harness_sql.py`): in an empty
directory, put the harness as `harness.py`, the query as `solution.sql`, `tables.json`
(`[{"name", "columns": [[name, type], …], "key": […]}, …]`) and `cases.json` (each case's `args`),
then run

```sh
runtime/python/bin/python3 -I -B -X utf8=1 harness.py "$PWD/runtime/postgres" 3>results.jsonl
```

It starts a Postgres of its own in that directory and writes one line per case: `output` is what
`expected` should be. `MORECODE_SQL_SEED=x` inserts the rows in another order. It exits with 70 and
says why on stderr when it is itself what failed.

## A run

1. The box gets the harness, `solution.sql`, the cases, Postgres and its ready-made database
   (read-only).
2. The harness unpacks the database, starts Postgres on a private socket with no network, and logs in
   as an ordinary user who owns nothing but the practice database. No administrator can log in.
3. It creates the tables and has Postgres prepare the query against them: an error there is a syntax
   error with its place. For each case it opens a transaction, inserts the rows shuffled with a seed
   that is the case's own, runs the query, reads the rows and rolls back.
4. It writes today's lines to file descriptor 3, so the pipeline, the events and the verdicts stay.

- **Time** is the query's own, on the wall clock, as the work is in another process. The limits of the
  sandbox stop a runaway query from outside, since a query can lift Postgres's own timeout.
- **Large results** are read in chunks and given up on past a limit. A forgotten join condition gives
  "more rows than expected" instead of using up the memory.
- **Memory** is not shown: it would be Postgres's, not the query's.

## Comparing rows

- Numbers compare by value, whatever their type: `98`, `98.00` and `98.0` are equal. A `float` gets a
  tolerance.
- `NULL` equals only `NULL`. A timestamp at midnight equals its date, so `date_trunc` needs no cast.
- Without `ordered`, rows compare as a multiset: a duplicate row counts.
- The reasons are SQL's: "2 rows missing, such as (Sales, Ana)", "column `total` is missing",
  "right rows, wrong order".

A problem's cases must not have two right answers. `pack check` runs the reference on two shuffles and
refuses the problem if they differ, which finds an order with ties. A problem never depends on today's
date.

## The editor

- **Errors as you type:** Postgres prepares the query against empty tables, inside the sandbox. It
  gives a position and often the fix ("Perhaps you meant to reference the column employees.salary").
  It reports one error at a time.
- **Tables** beside the statement, with their columns and types. The examples in the statement are
  drawn from the cases, so they are never out of step.
- **Autocomplete** of tables, columns and keywords, from CodeMirror's SQL mode with its Postgres
  dialect.
- **Results as tables**, with missing, extra and misplaced rows marked. Custom cases are edited as
  rows.
- **Format** uses `sqlformat` only behind a check that every literal, comment and name came through
  unchanged, and otherwise says that it could not format the code. If that refuses too often, Format
  is left out of the first version.

## Where the code assumes Python, or Algorithms

| Place | Change |
|---|---|
| `progress::LANGUAGE` (one constant, used by drafts, runs, reviews, Today and the path) | The problem's own language |
| `routes/solving.rs`: lint and format take code alone | They take the problem or the language; `.py` files work as before |
| `today.rs`: only Algorithms has problems, a next step and solves | Each subject counts its own |
| `GET /api/problems`, pick, stats | A `subject` filter, and `subject` and `language` on each problem. Without it Algorithms' list would show SQL's problems |
| `addresses.ts` `hasProblems`, `places.ts`, `review/groups.ts`, `JumpBox.tsx` | By subject. SQL's list is `/subjects/sql/problems`; a problem stays at `/problems/<slug>` |
| `catalog/scaffold.rs` | `new-problem` for SQL, in a pack of its own as `local` is Algorithms' |
| `Runtime::resolve` | Also looks for Postgres; `doctor` says when it is missing |

The CLI and MCP keep their commands. The problem says which language a file is in.

## Building Postgres

- A workflow builds it on Ubuntu 22.04 for x86-64 and ARM, on runners we already use, without ICU,
  OpenSSL or the extensions. It makes the ready-made database on the same architecture.
- The archives go to a release of this repository, and `runtime.lock` pins them by checksum, so
  `fetch-runtime.sh` gets them as it gets Python.
- Its licence (PostgreSQL, permissive) goes in the packages' notices.
- A new minor version is a new archive and new lines in the lock.

## Risks

| Risk | What we do |
|---|---|
| In Docker, a killed Postgres leaves a small shared memory segment behind, and the kernel allows 4,096 | The clean-up of a run's user also removes its segments; a test kills many runs |
| The memory limit counts the unpacked database too (about 18 MB) | Measure in the real cgroup first; SQL gets its own floor |
| AppArmor on Ubuntu 24.04 | `apparmor-smoke.sh` judges a SQL problem as well |
| A run without bubblewrap shares the machine's file system | The socket is in the run's private folder; the start-up warning already covers the rest |
| Problems with weak cases accept wrong answers | Every problem ships wrong queries that must fail |

## The learning path

24 lessons and 50 problems. Titles are working titles.

| Topic | Lessons | Problems |
|---|---|---|
| Basics | How a query runs · Filters and NULL · Sorting, DISTINCT and LIMIT · CASE | Big orders · Never contacted · Cheapest products · Cities we ship to · Price bands · Refund or nothing · Second highest salary |
| Aggregation | GROUP BY and HAVING · Counting the right thing · Conditional totals | Orders per customer · Busy departments · Revenue by status · Buyers per product · Average basket · Bought everything · Acceptance rate |
| Joins | Inner and outer joins · Rows with no match · A table joined to itself · Double counting | Orders with names · Customers without orders · Paid more than the manager · Never sold · Revenue per category · The doubled total · Same city · Bought together |
| Subqueries and CTEs | Subqueries · CTEs · Recursive CTEs | Above the department's average · Latest order · Share of the category · Above-average spenders · Reporting chain · Bill of materials |
| Window functions | Ranking · Running totals and frames · LAG and LEAD · Top N per group | Salary ranks · Top three salaries · Running balance · Seven-day average · Day over day · First and last purchase · Share of the total · Quartiles · Median salary |
| Dates and text | Dates and buckets · Text | Monthly revenue · Days with no sales · Signups by weekday · Email domains · Account ages |
| Interview patterns | Gaps and islands · Sessions and funnels · Retention · Duplicates and latest rows | Longest streak · Missing invoice numbers · Sessions from events · Signup funnel · Day seven retention · Duplicate customers · Overlapping bookings · Peak users online |

Basics comes first, then Aggregation and Joins, then Subqueries and CTEs, then Window functions and
Dates and text. Interview patterns needs all of them.

- **A few shared sets of tables** (a shop, a company's staff, a streaming app) run through the
  problems, so a reader learns a schema once.
- **Each problem has** 10 to 15 cases: two or three small examples written by hand, then generated ones
  with empty tables, NULLs, ties and duplicates, and at least three wrong queries that must fail.
- Indexes and query plans are linked to in System design (`database-indexing`), not taught again.

## The work

| # | Issue | Waits for |
|---|---|---|
| 1 | Build Postgres for both architectures; pin, fetch, resolve and `doctor` | |
| 2 | Pack format: `language`, `[sql]`, optional `signature`, `.sql` files | |
| 3 | The SQL harness in every sandbox mode, Docker and the memory limit included | 1, 2 |
| 4 | Comparing rows, with SQL's reasons | 2 |
| 5 | Hostile queries: a corpus beside Python's | 3 |
| 6 | The server, CLI and MCP by subject: lists, pick, Today, reviews, stats | 2 |
| 7 | Lint through Postgres; Format behind its check | 3 |
| 8 | The app by subject: pages, addresses, Today, Review, the jump box | 6 |
| 9 | The workspace for SQL: tables, editor, result tables, custom rows | 3, 4, 6 |
| 10 | Content tools: scaffold, build cases, wrong queries, the two-shuffle check | 3, 4 |
| 11 | The pack with five problems and one lesson, and a SQL step in the end-to-end test | 7, 8, 9, 10 |
| 12 to 18 | One issue per topic: its lessons and problems | 11 |
| 19 | A pass over the whole subject | 12 to 18 |
| 20 | Release 0.12.0 | 19 |

**Issue 3 is the one to do early.** What is still unproven is in it. After issue 11 a person can solve
SQL problems in the app, and the rest is content that can be written in parallel. Issues 1 and 2 can
start at once.

`develop` must not ship a half-made subject: until issue 11 lands there is no SQL pack, so the app
shows nothing new.
