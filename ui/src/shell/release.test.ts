import fc from "fast-check";
import { afterEach, describe, expect, test, vi } from "vitest";
import { askGitHub, isNewer, releaseFrom } from "./release";

const triple = fc.tuple(fc.nat(99), fc.nat(99), fc.nat(99));
const said = (parts: readonly number[]) => parts.join(".");
const signal = () => new AbortController().signal;

describe("which release is newer", () => {
  test("a version is never newer than itself, and of two others exactly one is", () => {
    fc.assert(
      fc.property(triple, triple, (a, b) => {
        const same = said(a) === said(b);
        expect(isNewer(said(a), said(b)) !== isNewer(said(b), said(a))).toBe(!same);
      }),
    );
  });

  test.each([
    ["0.14.0", "0.13.0", true],
    ["0.10.0", "0.9.9", true],
    ["0.13.0", "0.14.0", false],
    ["0.14.0", "0.14.0-rc.1", true],
    ["0.14.0-rc.1", "0.13.0", false],
    ["0.13.0", "dev", false],
    ["latest", "0.13.0", false],
  ])("%s over %s: %s", (version, running, newer) => {
    expect(isNewer(version, running)).toBe(newer);
  });
});

describe("GitHub's answer", () => {
  test("is its version, its page, and its notes up to the Install block", () => {
    expect(
      releaseFrom({
        tag_name: "v0.14.0",
        body: "### Fixes\r\n\r\n- One\r\n\r\n## Install\r\n\r\nsh",
      }),
    ).toEqual({
      version: "0.14.0",
      notes: "### Fixes\n\n- One",
      page: "https://github.com/timscave/morecode/releases/tag/v0.14.0",
    });
  });

  test.each([
    null,
    [],
    {},
    { tag_name: "v0.14.0", prerelease: true },
    { tag_name: "v0.14.0", draft: true },
    { tag_name: "v0.14.0-rc.1" },
    { tag_name: "../../evil" },
  ])("%j is no release", (body) => {
    expect(releaseFrom(body)).toBeNull();
  });
});

describe("asking GitHub", () => {
  afterEach(() => void vi.unstubAllGlobals());

  test("sends no cookie and no address of the page", async () => {
    const fetch = vi.fn(async (_url: string, _init: RequestInit) =>
      Response.json({ tag_name: "v0.14.0", body: "" }),
    );
    vi.stubGlobal("fetch", fetch);
    expect((await askGitHub(signal())).version).toBe("0.14.0");
    expect(fetch).toHaveBeenCalledTimes(1);
    const [url, init] = fetch.mock.calls[0] ?? [];
    expect(url).toBe("https://api.github.com/repos/timscave/morecode/releases/latest");
    expect(init).toMatchObject({ credentials: "omit", referrerPolicy: "no-referrer" });
  });

  test.each([
    ["no network", () => Promise.reject(new TypeError("Failed to fetch")), "could not be reached"],
    ["the rate limit", async () => new Response("", { status: 403 }), "Try again in an hour"],
    ["a failure", async () => new Response("", { status: 502 }), "answered 502"],
    ["another page", async () => new Response("<html>"), "not a release"],
  ])("%s is said in words", async (_name, fetch, words) => {
    vi.stubGlobal("fetch", fetch);
    await expect(askGitHub(signal())).rejects.toThrow(words);
  });
});
