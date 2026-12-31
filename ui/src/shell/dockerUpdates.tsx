/*
 * Updates in Docker (docs/architecture/updates.md, "In Docker"). A container cannot replace itself,
 * so the page only looks for a newer release, says so, and shows how to update by hand
 * (`UpdateGuide`). Nothing of it exists with the desktop shell, or outside a container.
 */
import {
  createContext,
  type ReactNode,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { unwrap } from "../api/client";
import { useApi } from "../api/context";
import { useDesktop } from "./desktop";
import { type AskRelease, isNewer, type Release, releaseOf } from "./release";
import { useSandboxLevel } from "./SandboxNotice";
import { UpdateGuide } from "./UpdateGuide";

/** How long an answer is good for, across reloads and tabs. */
export const EVERY_MS = 4 * 60 * 60 * 1000;
/** How often an open page looks whether that long has passed. */
const LOOK_MS = 10 * 60 * 1000;

/** Without one nothing goes online: the tests and `dev:mock` say what the latest release is. */
const AskContext = createContext<AskRelease>(() =>
  Promise.reject(new Error("Updates are not looked for here.")),
);
export const AskReleaseProvider = AskContext.Provider;

/** What this browser keeps: whether to look, and what the last look found. */
export interface Kept {
  readonly on: boolean;
  /** Milliseconds, or null for never. */
  readonly checkedAt: number | null;
  readonly latest: Release | null;
}

export const KEY = "morecode.updates";
const NEVER: Kept = { on: true, checkedAt: null, latest: null };
const OFF: Kept = { on: false, checkedAt: null, latest: null };

/** What is stored, or the default where it is missing or makes no sense. */
export function readKept(): Kept {
  try {
    const stored = JSON.parse(localStorage.getItem(KEY) ?? "null");
    if (typeof stored !== "object" || stored === null) return NEVER;
    if (stored.on === false) return OFF;
    const latest = releaseOf(stored.latest?.version, stored.latest?.notes);
    return latest && Number.isFinite(stored.checkedAt)
      ? { on: true, checkedAt: stored.checkedAt, latest }
      : NEVER;
  } catch {
    return NEVER;
  }
}

function writeKept(kept: Kept): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(kept));
  } catch {
    // Storage blocked: it holds until the page is closed.
  }
}

export interface DockerUpdates {
  /** The version running, once known. */
  readonly running: string | null;
  readonly on: boolean;
  readonly setOn: (on: boolean) => void;
  readonly checkedAt: number | null;
  /** The latest release, when it is newer than the one running. */
  readonly found: Release | null;
  readonly checking: boolean;
  /** Why the check that was asked for failed; a timed one fails in silence. */
  readonly problem: string | null;
  readonly check: () => void;
  readonly openGuide: () => void;
}

const UpdatesContext = createContext<DockerUpdates | null>(null);

/** Null outside Docker. */
export const useDockerUpdates = () => useContext(UpdatesContext);

export function DockerUpdatesProvider({ children }: { children: ReactNode }) {
  const level = useSandboxLevel();
  const desktop = useDesktop();
  const updates = useUpdates(level === "container" && desktop === null);
  const [guide, setGuide] = useState(false);
  const openGuide = useCallback(() => setGuide(true), []);
  const value = useMemo(() => updates && { ...updates, openGuide }, [updates, openGuide]);
  return (
    <UpdatesContext value={value}>
      {children}
      {/* Here, over every screen: it has to stay while the server it came from is replaced. */}
      {guide && value && (
        <UpdateGuide
          running={value.running}
          release={value.found}
          onClose={() => setGuide(false)}
        />
      )}
    </UpdatesContext>
  );
}

function useUpdates(inDocker: boolean): Omit<DockerUpdates, "openGuide"> | null {
  const api = useApi();
  const ask = useContext(AskContext);
  const [running, setRunning] = useState<string | null>(null);
  const [kept, setKept] = useState(readKept);
  const [checking, setChecking] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  /** The check under way. */
  const current = useRef<AbortController | null>(null);

  useEffect(() => {
    if (!inDocker) return;
    const controller = new AbortController();
    api.client
      .GET("/api/health", { signal: controller.signal })
      .then((result) => {
        if (!controller.signal.aborted) setRunning(unwrap(result).version);
      })
      .catch(() => {});
    return () => controller.abort();
  }, [api, inDocker]);

  const keep = useCallback((next: Kept) => {
    writeKept(next);
    setKept(next);
  }, []);

  const stop = useCallback(() => {
    current.current?.abort();
    current.current = null;
    setChecking(false);
  }, []);

  const look = useCallback(
    async (asked: boolean) => {
      if (current.current) return;
      const controller = new AbortController();
      current.current = controller;
      setChecking(true);
      setProblem(null);
      try {
        const latest = await ask(controller.signal);
        if (!controller.signal.aborted) keep({ on: true, checkedAt: Date.now(), latest });
      } catch (error) {
        if (asked && !controller.signal.aborted) {
          setProblem(error instanceof Error ? error.message : String(error));
        }
      } finally {
        if (current.current === controller) {
          current.current = null;
          setChecking(false);
        }
      }
    },
    [ask, keep],
  );

  // Another tab looked, or turned it off.
  useEffect(() => {
    const changed = (event: StorageEvent) => {
      if (event.key === KEY || event.key === null) setKept(readKept());
    };
    window.addEventListener("storage", changed);
    return () => window.removeEventListener("storage", changed);
  }, []);

  const { on } = kept;
  useEffect(() => {
    if (!inDocker || !on) return;
    let tried: number | null = null;
    const fresh = (at: number | null) => {
      const age = at === null ? -1 : Date.now() - at;
      // Below 0 the clock was set back, and nothing is known.
      return age >= 0 && age < EVERY_MS;
    };
    const lookIfDue = () => {
      // Read again: another tab may have looked.
      if (document.hidden || fresh(tried) || fresh(readKept().checkedAt)) return;
      tried = Date.now();
      void look(false);
    };
    lookIfDue();
    const timer = setInterval(lookIfDue, LOOK_MS);
    document.addEventListener("visibilitychange", lookIfDue);
    return () => {
      clearInterval(timer);
      document.removeEventListener("visibilitychange", lookIfDue);
      stop();
    };
  }, [inDocker, on, look, stop]);

  return useMemo(() => {
    if (!inDocker) return null;
    const { latest, checkedAt } = kept;
    return {
      running,
      on,
      setOn: (next) => {
        setProblem(null);
        keep(next ? NEVER : OFF);
      },
      checkedAt,
      found: latest && running !== null && isNewer(latest.version, running) ? latest : null,
      checking,
      problem,
      check: () => void look(true),
    };
  }, [inDocker, running, kept, on, checking, problem, keep, look]);
}
