import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { expect, test } from "vitest";
import { agentPrompt, updateLine } from "../src/shell/dockerGuide.ts";

const readme = readFileSync(resolve(import.meta.dirname, "../../README.md"), "utf8");

// The update guide's line is the README's update in one, and follows its logs to wait for the address.
test("the update guide's line runs the commands of the README", () => {
  const parts = updateLine("4400").split("; ");
  expect(parts).toHaveLength(4);
  for (const part of parts) expect(readme).toContain(part.replace("logs -f", "logs"));
});

test("an agent is told to back up as the README does", () => {
  const text = agentPrompt("99.0.0", "4400").replaceAll("NAME", "morecode");
  for (const command of [
    "docker exec morecode morecode backup /data/backup.db --force",
    "docker cp morecode:/data/backup.db morecode-backup.db",
  ]) {
    expect(text).toContain(command);
    expect(readme).toContain(command);
  }
});
