import { currentCompletions, startCompletion } from "@codemirror/autocomplete";
import { forceLinting, forEachDiagnostic } from "@codemirror/lint";
import { EditorView } from "@codemirror/view";
import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { createMemoryRouter } from "react-router";
import { afterEach, expect, test } from "vitest";
import { App } from "../App";
import { createApi } from "../api/client";
import { createMockApi } from "../api/mock";
import { routes } from "../routes";

/* SQL, a subject with problems of its own beside Algorithms' (docs/architecture/ui.md, "SQL"). */

const LIST = "/subjects/sql/problems";
const RIGHT = "SELECT id, total FROM orders WHERE total >= 100";
const FORGETS = "SELECT id, total FROM orders WHERE total > 100";

afterEach(() => localStorage.clear());

const withSql = () => createMockApi({ subjects: ["algorithms", "sql"] });

async function open(path: string, mock = withSql()) {
  const router = createMemoryRouter(routes, { initialEntries: [path] });
  render(<App api={createApi({ baseUrl: "http://mock", fetch: mock.fetch })} router={router} />);
  await screen.findByRole("main");
  return { mock, router };
}

const click = (element: Element) => act(async () => fireEvent.click(element));
const main = () => within(screen.getByRole("main"));
const banner = () => within(screen.getByRole("banner"));
const editor = () => {
  const found = document.querySelector<HTMLElement>(".cm-editor");
  const view = found && EditorView.findFromDOM(found);
  if (!view) throw new Error("There is no editor");
  return view;
};
const write = (text: string) =>
  act(async () =>
    editor().dispatch({
      changes: { from: 0, to: editor().state.doc.length, insert: text },
      selection: { anchor: text.length },
      userEvent: "input.type",
    }),
  );
async function openProblem(mock = withSql(), path = "/problems/big-orders?set=") {
  const opened = await open(path, mock);
  await waitFor(() => editor());
  return opened;
}
const cells = (table: HTMLElement) =>
  within(table)
    .getAllByRole("row")
    .map((row) => [...row.querySelectorAll("th, td")].map((cell) => cell.textContent));

test("its page has Learn and Problems, and each list has its own subject's problems", async () => {
  await open(LIST);
  expect(await screen.findByRole("heading", { level: 1, name: "SQL" })).toBeTruthy();
  const tabs = screen.getAllByRole("tab").map((tab) => tab.textContent);
  expect(tabs).toEqual(["Learn", "Problems 1"]);
  expect(await main().findByRole("link", { name: "Big Orders" })).toBeTruthy();
  expect(main().queryByRole("link", { name: "Two Sum" })).toBeNull();
  // The sets are Algorithms'.
  expect(main().queryByRole("combobox", { name: "Set" })).toBeNull();
});

test("Algorithms' list has none of SQL's problems", async () => {
  await open("/problems");
  expect(await main().findByRole("link", { name: "Two Sum" })).toBeTruthy();
  expect(main().queryByRole("link", { name: "Big Orders" })).toBeNull();
});

test("a problem goes back to SQL's list as it was left, and its neighbours are SQL's", async () => {
  const { router } = await open(`${LIST}?difficulty=easy`);
  await click(await main().findByRole("link", { name: "Big Orders" }));
  await waitFor(() => editor());
  await waitFor(() =>
    expect(banner().getByRole("link", { name: "Problems" }).getAttribute("href")).toBe(
      `${LIST}?difficulty=easy`,
    ),
  );
  expect(screen.getByText("1 of 1")).toBeTruthy();
  await act(async () => void (await router.navigate("/today")));
  // The sidebar's row leads there too.
  const row = within(screen.getByRole("navigation", { name: "Main" })).getByRole("link", {
    name: /SQL/,
  });
  expect(row.getAttribute("href")).toBe(`${LIST}?difficulty=easy`);
});

test("a problem opened by its address goes back to SQL's list", async () => {
  await openProblem(withSql(), "/problems/big-orders");
  await waitFor(() =>
    expect(banner().getByRole("link", { name: "Problems" }).getAttribute("href")).toBe(LIST),
  );
});

test("the statement has the tables and the examples, from the problem's own cases", async () => {
  await openProblem();
  const columns = screen.getByRole("table", { name: "Columns of orders" });
  expect(cells(columns)).toEqual([
    ["Column", "Type"],
    ["idkey", "integer"],
    ["customer", "text"],
    ["total", "numeric(10,2)"],
  ]);
  const example = within(screen.getByRole("region", { name: "Example" }));
  expect(cells(example.getByRole("table", { name: "Rows of orders" }))[2]).toEqual([
    "2",
    "NULL",
    "80.50",
  ]);
  expect(cells(example.getByRole("table", { name: "Answer of example" }))).toEqual([
    ["id", "total"],
    ["1", "120.00"],
    ["3", "100.00"],
  ]);
});

test("the editor is a query's: no Format, and the save shortcut only saves", async () => {
  const { mock } = await openProblem();
  expect(screen.getByText("PostgreSQL")).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Format" })).toBeNull();
  await write(`${RIGHT}   `);
  await act(async () => fireEvent.keyDown(document.body, { key: "s", ctrlKey: true }));
  await waitFor(() => expect(mock.data.drafts.get("big-orders")?.code).toBe(`${RIGHT}   `));
  expect(editor().state.doc.toString()).toBe(`${RIGHT}   `);
});

test("what Postgres refuses is marked where it is, as an error", async () => {
  await openProblem();
  await write("SELECT totl FROM orders");
  await act(async () => forceLinting(editor()));
  await waitFor(() => {
    const found: [number, number, string][] = [];
    forEachDiagnostic(editor().state, ({ severity }, from, to) => found.push([from, to, severity]));
    expect(found).toEqual([[7, 11, "error"]]);
  });
});

test.each([
  ["SELECT cust", "customer"],
  ["SELECT * FROM ord", "orders"],
  ["SELECT o. FROM orders o", "total", 9],
  ["SEL", "SELECT"],
  ["sel", "select"],
  ["SELECT date_tr", "date_trunc"],
])("completes %j with %s", async (text, label, at = text.length) => {
  await openProblem();
  await write(text);
  await act(async () => {
    editor().dispatch({ selection: { anchor: at } });
    startCompletion(editor());
  });
  await waitFor(() =>
    expect(currentCompletions(editor().state).map((one) => one.label)).toContain(label),
  );
});

test("a column is not drawn as a keyword, whatever PostgreSQL lists as one", async () => {
  await openProblem();
  await write("SELECT id FROM orders");
  const colours = () =>
    [...document.querySelectorAll(".cm-line span")].map((part) => part.textContent);
  await waitFor(() => expect(colours()).toContain("SELECT"));
  expect(colours()).not.toContain("id");
});

test("a wrong answer is shown beside the expected one, with the missing row marked", async () => {
  await openProblem();
  await write(FORGETS);
  await click(banner().getByRole("button", { name: "Run" }));
  const panel = within(await screen.findByRole("tabpanel", { name: /Case 1/ }));
  expect(panel.getByText("expected 2 rows, got 1; missing (3, 100.00)")).toBeTruthy();
  expect(cells(panel.getByRole("table", { name: "Your answer" }))).toEqual([
    ["id", "total"],
    ["1", "120.00"],
  ]);
  expect(cells(panel.getByRole("table", { name: "Expected" }))).toEqual([
    ["Difference", "id", "total"],
    ["", "1", "120.00"],
    ["−Missing", "3", "100.00"],
  ]);
  expect(panel.getByRole("table", { name: "Rows of orders" })).toBeTruthy();
  expect(panel.getByRole("button", { name: "Keep as test case" })).toBeTruthy();
});

test("an accepted Submit has no comparison with the reference and no memory", async () => {
  await openProblem();
  await write(RIGHT);
  await click(banner().getByRole("button", { name: "Submit" }));
  expect(await screen.findByText("Accepted")).toBeTruthy();
  expect(screen.queryByRole("figure", { name: /against the reference/ })).toBeNull();
  await click(screen.getByRole("tab", { name: "Submissions" }));
  const heads = await screen.findAllByRole("columnheader", { name: "Query time" });
  expect(heads).toHaveLength(1);
  expect(screen.queryByRole("columnheader", { name: "Memory" })).toBeNull();
});

test("a test case is edited as rows, from the first example's", async () => {
  const { mock } = await openProblem();
  await click(screen.getByRole("tab", { name: "Test cases" }));
  await click(screen.getByRole("tab", { name: "Add case" }));
  const form = within(screen.getByRole("form", { name: "Add a test case" }));
  const cell = (name: string) => form.getByRole<HTMLInputElement>("textbox", { name });
  expect(cell("orders, row 2, customer").value).toBe("");
  expect(form.queryByRole("textbox", { name: /Expected/ })).toBeNull();

  await click(form.getByRole("button", { name: "Remove row 1 of orders" }));
  await click(form.getByRole("button", { name: "Add a row to orders" }));
  const type = (name: string, value: string) =>
    act(async () => fireEvent.change(cell(name), { target: { value } }));
  await type("orders, row 3, id", "four");
  await click(form.getByRole("button", { name: "Add case" }));
  expect(form.getByRole("alert").textContent).toBe("orders, row 3, id: write a whole number.");
  expect(mock.data.cases.get("big-orders")).toBeUndefined();

  await type("orders, row 3, id", "4");
  await type("orders, row 3, total", "250.00");
  await click(form.getByRole("button", { name: "Add case" }));
  await waitFor(() =>
    expect(mock.data.cases.get("big-orders")?.[0]?.input).toEqual([
      [
        [2, null, "80.50"],
        [3, "Bo", "100.00"],
        [4, null, "250.00"],
      ],
    ]),
  );
});

test("Today picks SQL's half-done topic up at its next problem", async () => {
  const mock = withSql();
  const page = mock.data.wiki.find(({ subject }) => subject === "sql");
  if (page) page.read_at = Date.UTC(2026, 11, 1);
  await open("/today", mock);
  expect(await main().findByText("Continue Basics")).toBeTruthy();
  expect(main().getByText("SQL · lesson read · 0 of 1 problems solved")).toBeTruthy();
  const solve = main().getByRole("link", { name: "Solve Big Orders" });
  expect(solve.getAttribute("href")).toBe("/problems/big-orders");
});

test("Today continues an SQL problem left half done, and has no second card for SQL", async () => {
  const { router } = await openProblem();
  await write(FORGETS);
  await act(async () => void (await router.navigate("/today")));
  expect(await main().findByText("Continue Big Orders")).toBeTruthy();
  const lesson = main().getAllByRole("link", { name: "Open lesson" })[0];
  expect(lesson?.getAttribute("href")).toBe("/subjects/sql/learn/basics");
  expect(main().queryByText("Continue Basics")).toBeNull();
});

test("a problem opened from SQL's lesson goes back to it", async () => {
  await openProblem(withSql(), "/problems/big-orders?from=wiki&page=sql-how-a-query-runs");
  const back = await banner().findByRole("link", { name: /How a query runs/ });
  expect(back.getAttribute("href")).toBe("/subjects/sql/learn/basics");
});

test("the problem's Lesson tab shows SQL's lesson, and links to it", async () => {
  await openProblem();
  await click(screen.getByRole("tab", { name: "Lesson" }));
  const link = await screen.findByRole("link", { name: "Open the lesson" });
  expect(link.getAttribute("href")).toBe("/subjects/sql/learn/basics");
});
