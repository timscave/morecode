/*
 * The latest release, as a browser asks GitHub for it (docs/architecture/updates.md, "In Docker").
 * Stable releases only, as the image has no nightly.
 */

const REPO = "timscave/morecode";
const LATEST = `https://api.github.com/repos/${REPO}/releases/latest`;
const TIMEOUT_MS = 15_000;

/** The README's Docker section, for a container that was not started as it says. */
export const DOCKER_README = `https://github.com/${REPO}#docker`;

export interface Release {
  readonly version: string;
  /** Markdown, cut before the Install block. */
  readonly notes: string;
  /** Its page on GitHub. */
  readonly page: string;
}

/** Asks for the latest release. Rejects with a message for a person. */
export type AskRelease = (signal: AbortSignal) => Promise<Release>;

const VERSION = /^(\d+)\.(\d+)\.(\d+)(-[0-9A-Za-z.-]+)?$/;

const isStable = (version: string) => VERSION.exec(version)?.[4] === undefined;

/**
 * Whether the stable `version` is above `running`. A release candidate is below its own release. False
 * when either is not a version, or `version` is not a stable one.
 */
export function isNewer(version: string, running: string): boolean {
  const [a, b] = [VERSION.exec(version), VERSION.exec(running)];
  if (!a || !b || !isStable(version)) return false;
  for (const at of [1, 2, 3]) {
    const difference = Number(a[at]) - Number(b[at]);
    if (difference !== 0) return difference > 0;
  }
  return !isStable(running);
}

/** A release from its version and notes, or null when that is no stable version. */
export function releaseOf(version: unknown, notes: unknown): Release | null {
  if (typeof version !== "string" || !VERSION.test(version) || !isStable(version)) return null;
  return {
    version,
    notes: typeof notes === "string" ? notes : "",
    page: `https://github.com/${REPO}/releases/tag/v${version}`,
  };
}

/** What GitHub answers for a release, or null when it is not one to offer. */
export function releaseFrom(body: unknown): Release | null {
  if (typeof body !== "object" || body === null) return null;
  const { tag_name, body: text, draft, prerelease } = body as Record<string, unknown>;
  if (typeof tag_name !== "string" || draft === true || prerelease === true) return null;
  const whole = typeof text === "string" ? text.replaceAll("\r\n", "\n") : "";
  // `scripts/release.py` ends the notes with how to install, which the guide says better.
  const install = /^## Install[ \t]*$/m.exec(whole);
  const notes = (install ? whole.slice(0, install.index) : whole).trim();
  return releaseOf(tag_name.replace(/^v/, ""), notes);
}

/** The one request MoreCode's page makes to another server. */
export const askGitHub: AskRelease = async (signal) => {
  let response: Response;
  try {
    response = await fetch(LATEST, {
      signal: AbortSignal.any([signal, AbortSignal.timeout(TIMEOUT_MS)]),
      headers: { Accept: "application/vnd.github+json" },
      credentials: "omit",
      referrerPolicy: "no-referrer",
    });
  } catch {
    throw new Error("GitHub could not be reached. Is this computer online?");
  }
  if (response.status === 403 || response.status === 429) {
    throw new Error("GitHub takes no more checks from here for now. Try again in an hour.");
  }
  if (!response.ok) throw new Error(`GitHub answered ${response.status}.`);
  const release = releaseFrom(await response.json().catch(() => null));
  if (!release) throw new Error("GitHub's answer was not a release.");
  return release;
};
