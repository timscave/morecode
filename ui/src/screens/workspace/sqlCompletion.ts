/*
 * Completion for a query: the problem's tables and columns, those of an alias after its dot,
 * PostgreSQL's keywords and the functions a query is likely to need. A keyword comes in the case it
 * is being typed in: `sel` gives `select`, `SEL` gives `SELECT`.
 */
import type { Completion, CompletionSource } from "@codemirror/autocomplete";
import {
  keywordCompletionSource,
  PostgreSQL,
  SQLDialect,
  schemaCompletionSource,
} from "@codemirror/lang-sql";
import { syntaxTree } from "@codemirror/language";
import type { SqlTable } from "./rows";

const FUNCTIONS =
  "abs age array_agg avg bool_and bool_or ceil coalesce concat concat_ws count cume_dist date_bin " +
  "date_part date_trunc dense_rank extract first_value floor generate_series greatest initcap lag " +
  "last_value lead least left length lower lpad ltrim max min mod mode nth_value ntile nullif " +
  "percent_rank percentile_cont percentile_disc position power rank regexp_replace replace reverse " +
  "right round row_number rtrim sign split_part sqrt starts_with string_agg strpos substring sum " +
  "to_char to_date trim trunc upper width_bucket";

const WORD = /\w+/;
const NOT_CODE = new Set(["String", "LineComment", "BlockComment", "QuotedIdentifier"]);

/**
 * PostgreSQL without the words that these tables and columns are named after: it lists `id`, `name`
 * and `day` as keywords, and a column is not one.
 */
export function dialectOf(tables: readonly SqlTable[]): SQLDialect {
  const names = new Set(
    tables.flatMap((table) => [table.name, ...table.columns.map(({ name }) => name)]),
  );
  const without = (words = "") =>
    words
      .split(" ")
      .filter((word) => !names.has(word))
      .join(" ");
  const { keywords, types, ...rest } = PostgreSQL.spec;
  return SQLDialect.define({ ...rest, keywords: without(keywords), types: without(types) });
}

/** What completes in a query of a problem with these tables. */
export function sqlSources(
  tables: readonly SqlTable[],
  dialect: SQLDialect = dialectOf(tables),
): CompletionSource[] {
  const lower = keywordCompletionSource(dialect);
  const upper = keywordCompletionSource(dialect, true);
  const names = schemaCompletionSource({
    dialect,
    schema: Object.fromEntries(
      tables.map((table) => [
        table.name,
        table.columns.map(({ name, type }): Completion => ({ label: name, detail: type })),
      ]),
    ),
  });
  // A column is offered by itself too, with the tables that have it.
  const owners = new Map<string, string[]>();
  for (const table of tables) {
    for (const { name } of table.columns) {
      owners.set(name, [...(owners.get(name) ?? []), table.name]);
    }
  }
  const columns = [...owners].map(
    ([label, of]): Completion => ({ label, detail: of.join(", "), boost: 1 }),
  );
  const functions = FUNCTIONS.split(" ").map(
    (label): Completion => ({ label, detail: "function", boost: -1 }),
  );

  /** `source` where a bare word is being typed: not after a dot, in a string or in a comment. */
  const bare =
    (source: CompletionSource): CompletionSource =>
    (context) => {
      const word = context.matchBefore(WORD);
      if (!word && !context.explicit) return null;
      const from = word?.from ?? context.pos;
      if (context.state.sliceDoc(from - 1, from) === ".") return null;
      if (NOT_CODE.has(syntaxTree(context.state).resolveInner(context.pos, -1).name)) return null;
      return source(context);
    };
  return [
    names,
    bare((context) => ({
      from: context.matchBefore(WORD)?.from ?? context.pos,
      options: [...columns, ...functions],
      validFor: /^\w*$/,
    })),
    bare((context) => {
      const typed = context.matchBefore(WORD)?.text ?? "";
      return (/[A-Z]/.test(typed) && typed === typed.toUpperCase() ? upper : lower)(context);
    }),
  ];
}
