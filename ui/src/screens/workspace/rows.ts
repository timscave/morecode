/*
 * An SQL problem's values (docs/architecture/ui.md, "SQL"): the rows of a table, a query's answer
 * (`{"columns": […], "rows": [[…], …]}`), what each cell shows, and which rows of a wrong answer are
 * not the expected ones. The verdict and its reason are the judge's
 * (`crates/morecode-judge/src/check/rows.rs`); this only marks the rows, by the same rules.
 */
import type { Schemas } from "../../api/client";

export type SqlTable = Schemas["SqlTable"];
export type Row = readonly unknown[];

export interface Answer {
  readonly columns: readonly string[];
  readonly rows: readonly Row[];
}

const isRows = (value: unknown): value is readonly Row[] =>
  Array.isArray(value) && value.every(Array.isArray);

/** A query's answer; null for anything else, such as an answer that was cut off. */
export function readAnswer(value: unknown): Answer | null {
  if (typeof value !== "object" || value === null) return null;
  const { columns, rows } = value as Partial<Record<keyof Answer, unknown>>;
  if (!Array.isArray(columns) || !columns.every((one) => typeof one === "string")) return null;
  return isRows(rows) ? { columns, rows } : null;
}

/** The rows of one table of a case's input; none for a value that is not a table. */
export const readRows = (value: unknown): readonly Row[] => (isRows(value) ? value : []);

/** What a cell says. A NULL is drawn apart, so that it cannot be taken for the text "NULL". */
export const cellText = (value: unknown): string =>
  value === null || value === undefined
    ? "NULL"
    : typeof value === "string"
      ? value
      : JSON.stringify(value);

const NUMBER = /^-?\d+(?:\.\d+)?$/;
const MIDNIGHT = /^(\d{4}-\d\d-\d\d) 00:00:00(?:\+00)?$/;

/** Whether a column holds numbers alone, NULLs aside: those are lined up on the right. */
export const isNumeric = (rows: readonly Row[], column: number): boolean => {
  const values = rows.map((row) => row[column]).filter((value) => value != null);
  return (
    values.length > 0 &&
    values.every(
      (value) => typeof value === "number" || (typeof value === "string" && NUMBER.test(value)),
    )
  );
};

/** One text for the values that are one value to the judge: `98`, `98.00`; a midnight, its date. */
function same(value: unknown): string {
  if (typeof value === "number" || (typeof value === "string" && NUMBER.test(value))) {
    // As far as the judge lets a float be off.
    return `#${Number(Number(value).toPrecision(10))}`;
  }
  if (typeof value === "string") return `'${MIDNIGHT.exec(value)?.[1] ?? value}`;
  return JSON.stringify(value ?? null);
}

export interface Difference {
  /** The expected rows, by their place, that the answer does not have. */
  readonly missing: ReadonlySet<number>;
  /** The answer's rows that are not expected. */
  readonly unexpected: ReadonlySet<number>;
  /** Of an answer whose rows are right and whose order is not: the first row out of place. */
  readonly misplaced: number | null;
}

/**
 * What differs between two answers, as multisets of rows with their columns matched by name; null
 * when the columns are not the same, as no row can then be told right or wrong.
 */
export function difference(expected: Answer, output: Answer): Difference | null {
  const places = expected.columns.map((column) => output.columns.indexOf(column));
  if (places.includes(-1) || output.columns.length !== expected.columns.length) return null;
  const wanted = expected.rows.map((row) => JSON.stringify(row.map(same)));
  const got = output.rows.map((row) => JSON.stringify(places.map((at) => same(row[at]))));
  const left = new Map<string, number[]>();
  got.forEach((row, at) => {
    left.set(row, [...(left.get(row) ?? []), at]);
  });
  const missing = new Set<number>();
  wanted.forEach((row, at) => {
    if (left.get(row)?.shift() === undefined) missing.add(at);
  });
  const unexpected = new Set([...left.values()].flat());
  const moved =
    missing.size + unexpected.size === 0 ? wanted.findIndex((row, i) => row !== got[i]) : -1;
  return { missing, unexpected, misplaced: moved < 0 ? null : moved };
}

/** A table being edited: each cell as it is typed. */
export type Cells = readonly (readonly string[])[];

/** How an empty text is typed, as an empty cell is NULL. */
const EMPTY = "''";

export const toCells = (rows: readonly Row[]): Cells =>
  rows.map((row) =>
    row.map((value) => (value === null ? "" : value === "" ? EMPTY : cellText(value))),
  );

const INTEGERS = new Set(["smallint", "integer", "bigint"]);

function parseCell(type: string, text: string): unknown {
  const typed = text.trim();
  if (type === "text") return text === "" ? null : text === EMPTY ? "" : text;
  if (typed === "") return null;
  if (INTEGERS.has(type)) {
    if (!/^-?\d+$/.test(typed)) throw new Error("write a whole number");
    const value = Number(typed);
    if (!Number.isSafeInteger(value)) {
      throw new Error("too large a number for this form; use `morecode case add`");
    }
    return value;
  }
  if (type === "double precision") {
    const value = Number(typed);
    if (!Number.isFinite(value)) throw new Error("write a number");
    return value;
  }
  if (type === "boolean") {
    if (/^(?:true|t)$/i.test(typed)) return true;
    if (/^(?:false|f)$/i.test(typed)) return false;
    throw new Error("write true or false");
  }
  // A numeric is sent as its text, to stay exact; a date and the rest are the text they are. The
  // server says what is not one.
  return typed;
}

/** The rows that were typed for `table`, or an error that names the cell. */
export function fromCells(table: SqlTable, cells: Cells): unknown[][] {
  return cells.map((row, at) =>
    table.columns.map(({ name, type }, column) => {
      try {
        return parseCell(type, row[column] ?? "");
      } catch (error) {
        const why = error instanceof Error ? error.message : String(error);
        throw new Error(`${table.name}, row ${at + 1}, ${name}: ${why}.`);
      }
    }),
  );
}
