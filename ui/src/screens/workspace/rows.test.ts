import fc from "fast-check";
import { expect, test } from "vitest";
import {
  type Answer,
  difference,
  fromCells,
  isNumeric,
  readAnswer,
  readRows,
  type SqlTable,
  toCells,
} from "./rows";

const answer = (columns: string[], ...rows: unknown[][]): Answer => ({ columns, rows });

const ORDERS: SqlTable = {
  name: "orders",
  key: ["id"],
  columns: [
    { name: "id", type: "integer" },
    { name: "customer", type: "text" },
    { name: "total", type: "numeric(10,2)" },
    { name: "paid", type: "boolean" },
    { name: "weight", type: "double precision" },
    { name: "day", type: "date" },
  ],
};

test("an answer is read as it is, and anything else is none", () => {
  expect(readAnswer({ columns: ["a"], rows: [[1]] })).toEqual({ columns: ["a"], rows: [[1]] });
  for (const other of [null, 3, "{", [], { columns: ["a"] }, { columns: [1], rows: [] }]) {
    expect(readAnswer(other)).toBeNull();
  }
  expect(readRows("no table")).toEqual([]);
});

test("missing and unexpected rows are marked, each as often as it differs", () => {
  const expected = answer(["id", "total"], [1, "5.00"], [1, "5.00"], [2, null]);
  const found = difference(expected, answer(["id", "total"], [1, "5.00"], [3, "7.00"]));
  expect(found).toEqual({ missing: new Set([1, 2]), unexpected: new Set([1]), misplaced: null });
});

test("a number is its value, a midnight is its date, and a NULL is only a NULL", () => {
  const same = (a: unknown, b: unknown) =>
    difference(answer(["x"], [a]), answer(["x"], [b]))?.missing.size === 0;
  expect(same("98.00", 98)).toBe(true);
  expect(same(0.1 + 0.2, 0.3)).toBe(true);
  expect(same("2026-03-01 00:00:00", "2026-03-01")).toBe(true);
  expect(same("2026-03-01 00:00:01", "2026-03-01")).toBe(false);
  expect(same(null, "")).toBe(false);
  expect(same(null, 0)).toBe(false);
  expect(same("Ana", "ana")).toBe(false);
});

test("columns are matched by name, and without the same names no row is marked", () => {
  const expected = answer(["id", "name"], [1, "Ana"]);
  expect(difference(expected, answer(["name", "id"], ["Ana", 1]))?.missing.size).toBe(0);
  expect(difference(expected, answer(["id"], [1]))).toBeNull();
  expect(difference(expected, answer(["id", "name", "x"], [1, "Ana", 1]))).toBeNull();
});

test("right rows in another order have the first one out of place, and nothing missing", () => {
  const found = difference(answer(["x"], [1], [2], [3]), answer(["x"], [1], [3], [2]));
  expect(found).toEqual({ missing: new Set(), unexpected: new Set(), misplaced: 1 });
});

test("numbers line up on the right, NULLs aside", () => {
  expect(isNumeric([[1], [null], ["2.50"]], 0)).toBe(true);
  expect(isNumeric([[1], ["two"]], 0)).toBe(false);
  expect(isNumeric([[null]], 0)).toBe(false);
});

test("a row that is typed is sent in the types of its columns", () => {
  const typed = [["7", "Ana", "12.50", "TRUE", "1.5", "2026-03-01"]];
  expect(fromCells(ORDERS, typed)).toEqual([[7, "Ana", "12.50", true, 1.5, "2026-03-01"]]);
  expect(fromCells(ORDERS, [["", "", "", "", "", ""]])).toEqual([Array(6).fill(null)]);
  // An empty text is written as SQL writes it.
  expect(fromCells(ORDERS, [["1", "''", "", "", "", ""]])[0]?.[1]).toBe("");
});

test.each([
  [["x"], "orders, row 1, id: write a whole number."],
  [["1.5"], "orders, row 1, id: write a whole number."],
  [
    ["9007199254740993"],
    "orders, row 1, id: too large a number for this form; use `morecode case add`.",
  ],
  [["1", "", "", "maybe"], "orders, row 1, paid: write true or false."],
  [["1", "", "", "", "heavy"], "orders, row 1, weight: write a number."],
])("a cell that is not of its type is named: %j", (row, message) => {
  expect(() => fromCells(ORDERS, [row])).toThrow(message);
});

test("rows come back from the form as they went in", () => {
  const row = fc.tuple(
    fc.option(fc.integer()),
    // The one text that cannot be typed is the sign for an empty one.
    fc.option(fc.string().filter((text) => text !== "''")),
    fc.option(fc.constantFrom("0.00", "12.50", "-3.10")),
    fc.option(fc.boolean()),
    fc.option(fc.double({ noNaN: true, noDefaultInfinity: true }).filter((n) => !Object.is(n, -0))),
    fc.option(fc.constantFrom("2026-03-01", "1999-12-31")),
  );
  fc.assert(
    fc.property(fc.array(row), (rows) => {
      expect(fromCells(ORDERS, toCells(rows))).toEqual(rows);
    }),
  );
});

test("an answer never differs from itself, in any order of its rows and columns", () => {
  const cell = fc.oneof(fc.constant(null), fc.integer(), fc.string(), fc.boolean());
  fc.assert(
    fc.property(fc.array(fc.tuple(cell, cell)), (rows) => {
      const expected = answer(["a", "b"], ...rows);
      const turned = answer(["b", "a"], ...rows.map(([a, b]) => [b, a]).reverse());
      const found = difference(expected, turned);
      expect(found?.missing.size).toBe(0);
      expect(found?.unexpected.size).toBe(0);
    }),
  );
});
