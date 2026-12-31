import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, beforeEach, expect, it } from "vitest";

// The package tests' clean Ubuntu comes from whichever registry gives it: a release must not wait
// for one that refuses GitHub's runners.
const script = join(import.meta.dirname, "../scripts/pull-ubuntu.sh");
let dir: string;

beforeEach(() => {
  dir = mkdtempSync(join(tmpdir(), "morecode-pull-ubuntu-"));
});
afterEach(() => rmSync(dir, { recursive: true, force: true }));

/** Runs it with an engine that gives only what matches `gives`, from its pull number `after` on. */
function pull(gives: string, { after = 1, env = {} }: { after?: number; env?: object } = {}) {
  const engine = join(dir, "engine");
  const log = join(dir, "pulls");
  writeFileSync(log, "");
  writeFileSync(
    engine,
    `#!/usr/bin/env bash
echo "$3" >>'${log}'
[[ "$3" == ${gives} && "$(wc -l <'${log}')" -ge ${after} ]] && exit
echo 'toomanyrequests: Data limit exceeded' >&2
exit 1
`,
    { mode: 0o755 },
  );
  const done = spawnSync(script, [], {
    encoding: "utf8",
    env: { ...process.env, CONTAINER_ENGINE: engine, MORECODE_SMOKE_WAITS: "0 0", ...env },
  });
  const pulls = readFileSync(log, "utf8").trim().split("\n");
  return { status: done.status, image: done.stdout.trim(), pulls, said: done.stderr };
}

it("takes the first registry's image, and asks no other", () => {
  const { status, image, pulls } = pull("*");
  expect(status).toBe(0);
  expect(image).toBe("public.ecr.aws/docker/library/ubuntu:24.04");
  expect(pulls).toEqual([image]);
});

it("goes to the next registry at once when one refuses", () => {
  const { status, image, pulls } = pull("mirror.gcr.io/*");
  expect(status).toBe(0);
  expect(image).toBe("mirror.gcr.io/library/ubuntu:24.04");
  expect(pulls).toHaveLength(2);
});

it("asks them all again after a wait", () => {
  const { status, image, pulls } = pull("*", { after: 5 });
  expect(status).toBe(0);
  expect(pulls).toHaveLength(5);
  expect(image).toBe(pulls[4]);
  expect(pulls[4]).toBe(pulls[1]);
});

it("fails when every registry refuses to the end", () => {
  const { status, image, pulls, said } = pull("nothing");
  expect(status).toBe(1);
  expect(image).toBe("");
  expect(pulls).toHaveLength(9);
  expect(said).toContain("could not pull");
});

it("pulls only the image it is told to", () => {
  const { status, pulls } = pull("nothing", { env: { MORECODE_SMOKE_IMAGE: "mine:1" } });
  expect(status).toBe(1);
  expect(new Set(pulls)).toEqual(new Set(["mine:1"]));
});
