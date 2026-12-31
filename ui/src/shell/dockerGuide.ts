/*
 * What the update guide says for each system, the line it gives to paste, and what it gives to tell an
 * AI agent. Their commands are the README's (README.md, "Docker"): a test holds them together.
 */
import { DOCKER_README } from "./release";

export const IMAGE = "ghcr.io/timscave/morecode:latest";

export const SYSTEMS = [
  {
    id: "windows",
    name: "Windows",
    terminal: "PowerShell",
    open: "Press the Windows key, type PowerShell, and press Enter.",
    paste: "Ctrl+V",
  },
  {
    id: "mac",
    name: "Mac",
    terminal: "Terminal",
    open: "Press Command+Space, type Terminal, and press Return.",
    paste: "Command+V",
  },
  {
    id: "linux",
    name: "Linux",
    terminal: "terminal",
    open: "Open the Terminal app from your applications.",
    paste: "Ctrl+Shift+V",
  },
] as const;

export type System = (typeof SYSTEMS)[number];

/** The system of the browser that says `agent`. */
export function systemOf(agent: string): System["id"] {
  if (/Windows/i.test(agent)) return "windows";
  return /Mac/i.test(agent) ? "mac" : "linux";
}

/**
 * The port of an address on this computer, or null when the page comes from another one: its
 * container was not started with the README's line, which only this computer can open.
 */
export function localPort(
  address: Pick<Location, "protocol" | "hostname" | "port">,
): string | null {
  if (address.protocol !== "http:") return null;
  if (!["127.0.0.1", "localhost", "[::1]"].includes(address.hostname)) return null;
  const port = address.port || "80";
  return /^\d+$/.test(port) ? port : null;
}

/**
 * Get the new version, remove the old container, start a new one on the same data, and wait for its
 * address. `;` is the one separator that PowerShell 5, bash and zsh share. It goes on after a
 * download that failed, and that starts the version there was.
 */
export function updateLine(port: string): string {
  return [
    `docker pull ${IMAGE}`,
    "docker rm -f morecode",
    `docker run -d --name morecode -p 127.0.0.1:${port}:4400 -v morecode:/data ${IMAGE}`,
    "docker logs -f morecode",
  ].join("; ");
}

/**
 * What to tell an AI agent that can use a terminal where MoreCode runs. It can look at how the
 * container was started, so unlike `updateLine` this holds for any name, volume or Compose file. The
 * data comes first: a backup before anything, and a stop wherever going on could lose some.
 */
export function agentPrompt(version: string | null, port: string | null): string {
  const to = version === null ? "" : ` (${version})`;
  const opened = port === null ? "" : ` I open MoreCode on port ${port}.`;
  return `Update MoreCode, which runs in Docker on this computer, to its latest version${to}. Keep all my data.

1. Find its container: its image is ghcr.io/timscave/morecode, and its name is usually "morecode". Use "docker inspect" to note its name, ports, mounts, environment and other options. If you find none, or several, ask me.
2. See what is mounted at /data: my progress is there. If nothing is, or it is an anonymous volume, stop and ask me. Never delete that volume or folder.
3. Save a backup: "docker exec NAME morecode backup /data/backup.db --force", then "docker cp NAME:/data/backup.db morecode-backup.db". If it fails, stop and tell me.
4. Run "docker pull ${IMAGE}". If it fails, stop and tell me.
5. If Docker Compose started the container, update it with Compose. If not, run "docker rm -f NAME", then "docker run" with the new image and the same name, ports, mounts and options as before.
6. Wait for the line "MoreCode is serving" in "docker logs NAME", and check the version with "docker exec NAME morecode --version".
7. Tell me the version, where the backup is, and the whole new address to open, with its token.${opened}

MoreCode's Docker instructions: ${DOCKER_README}`;
}
