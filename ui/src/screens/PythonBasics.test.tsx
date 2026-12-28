import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { createMemoryRouter } from "react-router";
import { afterEach, expect, test } from "vitest";
import { App } from "../App";
import { createApi } from "../api/client";
import { createMockApi } from "../api/mock";
import { routes } from "../routes";

/* Python basics, a subject for somebody new to the language, and the way to it from Today. */

const LEARN = "/subjects/python-basics/learn";
const NEW = "Start with Python basics";

afterEach(() => localStorage.clear());

type Mock = ReturnType<typeof createMockApi>;
/** Nothing read or solved yet, as on a first start. */
const fresh = (subjects: Parameters<typeof createMockApi>[0]) => {
  const mock = createMockApi(subjects);
  for (const problem of mock.data.problems) problem.status = "todo";
  for (const page of mock.data.wiki) page.read_at = null;
  return mock;
};
const withBasics = () => fresh({ subjects: ["algorithms", "python-basics", "sql"] });

async function open(path: string, mock: Mock = withBasics()) {
  const router = createMemoryRouter(routes, { initialEntries: [path] });
  render(<App api={createApi({ baseUrl: "http://mock", fetch: mock.fetch })} router={router} />);
  await screen.findByRole("main");
  return { mock, where: () => router.state.location.pathname };
}

const main = () => within(screen.getByRole("main"));
const click = (element: Element) => act(async () => fireEvent.click(element));
test("its row is under Algorithms, and its page has Learn and Problems of its own", async () => {
  const { where } = await open("/today");
  const nav = within(screen.getByRole("navigation", { name: "Main" }));
  const row = await nav.findByRole("link", { name: "Python basics" });
  const names = nav.getAllByRole("link").map((link) => link.textContent);
  expect(names.indexOf("Python basics")).toBe(names.indexOf("Algorithms") + 1);
  expect(row.querySelector(".lucide-sprout")).not.toBeNull();
  await click(row);
  expect(where()).toBe(LEARN);
  expect(await main().findByRole("link", { name: /First steps/ })).toBeTruthy();
  await click(screen.getByRole("tab", { name: /^Problems/ }));
  expect(where()).toBe("/subjects/python-basics/problems");
  expect(await main().findByRole("link", { name: "Last Digit" })).toBeTruthy();
  expect(main().queryByRole("link", { name: "Two Sum" })).toBeNull();
});

test("Algorithms' list has none of its problems", async () => {
  await open("/problems");
  expect(await main().findByRole("link", { name: "Two Sum" })).toBeTruthy();
  expect(main().queryByRole("link", { name: "Last Digit" })).toBeNull();
});

test("on a first start, Today has the way to it under Start here, and one primary button", async () => {
  const { where } = await open("/today");
  const start = await main().findByRole("heading", { name: "Start here" });
  const link = await main().findByRole("link", { name: NEW });
  expect(start.closest("section")?.contains(link)).toBe(true);
  expect(link.parentElement?.textContent).toBe(`New to Python? ${NEW}`);
  expect(document.querySelectorAll(".mc-today .mc-button-primary")).toHaveLength(1);
  await click(link);
  expect(where()).toBe(LEARN);
});

test.each([
  ["Algorithms", "two-sum", /of \d+ problems solved$/],
  ["Python basics", "last-digit", "Continue First steps"],
])("it is gone once %s is started", async (_, slug, card) => {
  const mock = withBasics();
  const problem = mock.data.problems.find((one) => one.slug === slug);
  if (!problem) throw new Error(`no problem ${slug}`);
  problem.status = "attempted";
  await open("/today", mock);
  await main().findByText(card);
  await screen.findByRole("link", { name: "SQL" });
  await waitFor(() => expect(main().queryByRole("link", { name: NEW })).toBeNull());
});

test("without its pack there is no way to it", async () => {
  await open("/today", fresh({ subjects: ["algorithms", "sql"] }));
  await main().findByRole("heading", { name: "Start here" });
  await screen.findByRole("link", { name: "SQL" });
  expect(main().queryByText(/New to Python/)).toBeNull();
});
