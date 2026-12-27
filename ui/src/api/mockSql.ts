/*
 * SQL in the mock: a small pack whose subject has problems, with one topic, its lesson and one
 * problem, and what the judge says of a query as far as the screens can tell.
 */
import type { Schemas } from "./client";
import type { MockPack } from "./mockPacks";

export const SQL_PACK: MockPack = {
  pack: "sql-core",
  topics: [["Basics"]],
  groups: [],
  pages: [
    {
      slug: "sql-how-a-query-runs",
      title: "How a query runs",
      topic: "Basics",
      markdown:
        "A query says which rows you want. `FROM` comes first, then `WHERE`, then `SELECT`.",
      overview: "Read rows from a table, and keep the ones you want.",
    },
  ],
  decks: new Map(),
  quizzes: [],
};

export const SQL_PROBLEM = {
  slug: "big-orders",
  pack: "sql-core",
  subject: "sql",
  language: "sql",
  title: "Big Orders",
  difficulty: "easy",
  topics: ["Basics"],
  status: "todo",
  starred: false,
  best_runtime_ns: null,
} as const satisfies Omit<Schemas["ProblemSummary"], "topics_hidden" | "topics"> & {
  topics: readonly string[];
};

const COLUMNS = ["id", "total"];
/** A case's rows, by whether the order is big, and what a query that forgets a row answers. */
const answer = (rows: readonly (readonly unknown[])[]) => ({ columns: COLUMNS, rows });

/** What `GET /api/problems/{slug}` has of its own for the problem. */
export const SQL_DETAIL: Pick<
  Schemas["ProblemDetail"],
  "signature" | "sql" | "statement" | "starter" | "examples" | "solution" | "hints" | "case_count"
> = {
  signature: {
    class: "",
    method: "",
    params: [{ name: "orders", type: "table" }],
    returns: "rows",
  },
  sql: {
    ordered: false,
    tables: [
      {
        name: "orders",
        key: ["id"],
        columns: [
          { name: "id", type: "integer" },
          { name: "customer", type: "text" },
          { name: "total", type: "numeric(10,2)" },
        ],
      },
    ],
  },
  statement: "Return the `id` and the `total` of each order of 100 or more.",
  starter: "-- Write your query here.\n",
  hints: ["`WHERE` keeps the rows you want."],
  solution: "Keep the orders of 100 or more with `WHERE total >= 100`.",
  examples: [
    {
      number: 1,
      args: [
        [
          [1, "Ana", "120.00"],
          [2, null, "80.50"],
          [3, "Bo", "100.00"],
        ],
      ],
      expected: answer([
        [1, "120.00"],
        [3, "100.00"],
      ]),
    },
  ],
  case_count: 2,
};

/** A pack case that is no example, so only a Submit tries it. */
export const SQL_HIDDEN_CASE = { number: 2, args: [[]], expected: answer([]) };

/** What Postgres says of a query that names a column no table has: `totl`, and nothing else. */
export function lintSql(code: string): Schemas["Lint"] {
  const from = code.indexOf("totl");
  if (from < 0) return { diagnostics: [] };
  return {
    diagnostics: [
      {
        code: "sql",
        message:
          'column "totl" does not exist\nPerhaps you meant to reference the column "orders.total".',
        span: { from, to: from + "totl".length },
        fix: null,
      },
    ],
  };
}

/** Why a query cannot be prepared, and what it answers to a case: `> 100` leaves out the 100.00. */
export function runSql(code: string): {
  syntax: Schemas["SyntaxError"] | null;
  answer: (expected: unknown) => { output: unknown; message: string | null };
} {
  const line = code.split("\n").findIndex((one) => one.includes("totl"));
  const forgets = /total > 100/.test(code);
  return {
    syntax:
      line < 0
        ? null
        : {
            type: "SQL error",
            line: line + 1,
            column: null,
            message: 'column "totl" does not exist',
            text: code.split("\n")[line] ?? null,
          },
    answer: (expected) => {
      const rows = (expected as { rows?: unknown[][] } | null)?.rows ?? [];
      const kept = forgets ? rows.filter(([, total]) => total !== "100.00") : rows;
      return kept.length === rows.length
        ? { output: answer(rows), message: null }
        : {
            output: answer(kept),
            message: "expected 2 rows, got 1; missing (3, 100.00)",
          };
    },
  };
}
