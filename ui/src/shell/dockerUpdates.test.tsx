import { act, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { createMemoryRouter } from "react-router";
import { afterEach, describe, expect, test, vi } from "vitest";
import { App } from "../App";
import { createApi } from "../api/client";
import { createMockApi, sandbox } from "../api/mock";
import { routes } from "../routes";
import { agentPrompt, localPort, systemOf, updateLine } from "./dockerGuide";
import { EVERY_MS, KEY, readKept } from "./dockerUpdates";
import type { AskRelease, Release } from "./release";

const NEW: Release = {
  version: "99.0.0",
  notes: "- Something new",
  page: "https://github.com/timscave/morecode/releases/tag/v99.0.0",
};

function open(
  path: string,
  answer: () => Promise<Release> = async () => NEW,
  level: "container" | "full" = "container",
) {
  const mock = createMockApi();
  mock.data.machine.sandbox = sandbox(level);
  const ask = vi.fn<AskRelease>(answer);
  const router = createMemoryRouter(routes, { initialEntries: [path] });
  const api = createApi({ baseUrl: "http://mock", fetch: mock.fetch });
  render(<App api={api} router={router} askRelease={ask} />);
  return { mock, ask, router };
}

const updateButton = () => screen.findByRole("button", { name: /^Update available/ });
const noButton = () => screen.queryByRole("button", { name: /^Update available/ });
const settled = () => act(async () => void (await new Promise((done) => setTimeout(done, 30))));
const section = () => screen.findByRole("region", { name: "Updates" });
const press = (name: string | RegExp) =>
  act(async () => void fireEvent.click(screen.getByRole("button", { name })));

afterEach(() => void Reflect.deleteProperty(window, "morecodeDesktop"));

describe("looking for a release", () => {
  test("a newer one shows the button, which opens the guide", async () => {
    open("/today");
    fireEvent.click(await updateButton());
    const guide = screen.getByRole("dialog", { name: "Update to MoreCode 99.0.0" });
    expect(guide.textContent).toContain("Something new");
    fireEvent.click(within(guide).getByRole("button", { name: "Close" }));
    expect(screen.queryByRole("dialog")).toBeNull();
  });

  test("the bar of a problem has the button too", async () => {
    open("/problems/longest-substring");
    const button = await updateButton();
    expect(screen.getByRole("banner").contains(button)).toBe(true);
  });

  test("the version running is no update", async () => {
    const { ask } = open("/today", async () => ({ ...NEW, version: "0.0.1" }));
    await waitFor(() => expect(ask).toHaveBeenCalled());
    await settled();
    expect(noButton()).toBeNull();
  });

  test("outside a container nothing is asked and there is no section", async () => {
    const { ask, mock } = open("/settings", undefined, "full");
    await waitFor(() => expect(mock.requests).toContain("GET /api/machine"));
    await screen.findByRole("region", { name: "About" });
    await settled();
    expect(ask).not.toHaveBeenCalled();
    expect(screen.queryByRole("region", { name: "Updates" })).toBeNull();
  });

  test("a failed check says nothing", async () => {
    const { ask } = open("/settings", () => Promise.reject(new Error("no network")));
    const updates = await section();
    await waitFor(() => expect(ask).toHaveBeenCalled());
    await settled();
    expect(updates.textContent).not.toContain("no network");
    expect(updates.textContent).toContain("Not checked yet.");
  });

  test("an answer is kept for four hours, over a reload", async () => {
    const latest = { version: NEW.version, notes: "" };
    localStorage.setItem(KEY, JSON.stringify({ on: true, checkedAt: Date.now() - 1000, latest }));
    const { ask } = open("/today");
    await updateButton();
    expect(ask).not.toHaveBeenCalled();
  });

  test("an older answer is asked for again", async () => {
    const latest = { version: NEW.version, notes: "" };
    const checkedAt = Date.now() - EVERY_MS - 1;
    localStorage.setItem(KEY, JSON.stringify({ on: true, checkedAt, latest }));
    const { ask } = open("/today");
    await waitFor(() => expect(ask).toHaveBeenCalledTimes(1));
  });

  test.each(["", "{", "null", "[]", '{"on":true,"checkedAt":"x","latest":{"version":"<b>"}}'])(
    "what is stored may be anything: %s",
    (stored) => {
      localStorage.setItem(KEY, stored);
      expect(readKept()).toEqual({ on: true, checkedAt: null, latest: null });
    },
  );
});

describe("the Settings section", () => {
  test("off hides the update and asks nothing, over a reload too", async () => {
    const { ask } = open("/settings");
    await updateButton();
    const toggle = within(await section()).getByRole("switch", { name: "Look for updates" });
    await act(async () => void fireEvent.click(toggle));
    expect(noButton()).toBeNull();
    expect((await section()).textContent).toContain("MoreCode does not go online");
    expect(ask).toHaveBeenCalledTimes(1);
    expect(readKept().on).toBe(false);
  });

  test("starting off asks nothing until it is turned on", async () => {
    localStorage.setItem(KEY, JSON.stringify({ on: false }));
    const { ask } = open("/settings");
    const toggle = within(await section()).getByRole("switch", { name: "Look for updates" });
    await settled();
    expect(ask).not.toHaveBeenCalled();
    await act(async () => void fireEvent.click(toggle));
    await updateButton();
    expect(ask).toHaveBeenCalledTimes(1);
  });

  test("turned off in another tab, it is off here", async () => {
    open("/settings");
    await updateButton();
    localStorage.setItem(KEY, JSON.stringify({ on: false }));
    act(() => void window.dispatchEvent(new StorageEvent("storage", { key: KEY })));
    expect(noButton()).toBeNull();
  });

  test("an answer that comes after it was turned off is dropped", async () => {
    let answer: (release: Release) => void = () => {};
    const held = new Promise<Release>((done) => {
      answer = done;
    });
    const { ask } = open("/settings", () => held);
    const toggle = within(await section()).getByRole("switch", { name: "Look for updates" });
    await waitFor(() => expect(ask).toHaveBeenCalled());
    await act(async () => void fireEvent.click(toggle));
    await act(async () => answer(NEW));
    expect(readKept()).toEqual({ on: false, checkedAt: null, latest: null });
  });

  test("Check now says why it failed", async () => {
    open("/settings", () => Promise.reject(new Error("GitHub could not be reached.")));
    const updates = await section();
    await settled();
    await press("Check now");
    expect(updates.textContent).toContain("The check failed: GitHub could not be reached.");
  });

  test("the guide is there with no newer version", async () => {
    open("/settings", async () => ({ ...NEW, version: "0.0.1" }));
    await section();
    await press("Show me how");
    screen.getByRole("dialog", { name: "How to update MoreCode" });
  });
});

describe("the guide", () => {
  test("says how for the computer picked", async () => {
    open("/settings");
    await section();
    await press("Show me how");
    const guide = screen.getByRole("dialog");
    fireEvent.click(within(guide).getByRole("radio", { name: "Mac" }));
    expect(guide.textContent).toContain("Command+Space");
    fireEvent.click(within(guide).getByRole("radio", { name: "Windows" }));
    expect(guide.textContent).toContain("Press the Windows key, type PowerShell");
  });

  test("copies what to tell an AI agent, with the version and the port", async () => {
    const writeText = vi.fn(async (_text: string) => {});
    Object.defineProperty(navigator, "clipboard", { value: { writeText }, configurable: true });
    try {
      open("/today");
      fireEvent.click(await updateButton());
      const guide = screen.getByRole("dialog");
      fireEvent.click(within(guide).getByText(/^Have an AI agent/));
      await press("Copy the instructions for an AI agent");
      expect(writeText).toHaveBeenCalledWith(agentPrompt("99.0.0", localPort(window.location)));
    } finally {
      Reflect.deleteProperty(navigator, "clipboard");
    }
  });

  test.each([
    ["99.0.0", "4400"],
    [null, null],
  ])("an agent backs up, then downloads, then replaces (%s, %s)", (version, port) => {
    const text = agentPrompt(version, port);
    const order = ["morecode backup /data", "docker pull", '"docker rm -f NAME"', '"docker run"'];
    const places = order.map((words) => text.indexOf(words));
    expect(places).not.toContain(-1);
    expect(places).toEqual([...places].sort((a, b) => a - b));
    expect(text).not.toMatch(/null|undefined/);
  });

  test("stays when the screen under it changes", async () => {
    const { router } = open("/settings");
    await section();
    await press("Show me how");
    await act(async () => void (await router.navigate("/today")));
    screen.getByRole("dialog");
  });

  test("its line has the port of the page", () => {
    expect(updateLine("8080")).toContain("-p 127.0.0.1:8080:4400 ");
  });

  test.each([
    ["http://127.0.0.1:4400/", "4400"],
    ["http://localhost:8080/", "8080"],
    ["http://localhost/", "80"],
    ["http://192.168.1.4:4400/", null],
    ["https://code.example.org/", null],
  ])("%s is on port %s of this computer", (address, port) => {
    expect(localPort(new URL(address))).toBe(port);
  });

  test.each([
    ["Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "windows"],
    ["Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)", "mac"],
    ["Mozilla/5.0 (X11; Linux x86_64)", "linux"],
  ])("%s is %s", (agent, system) => {
    expect(systemOf(agent)).toBe(system);
  });
});
