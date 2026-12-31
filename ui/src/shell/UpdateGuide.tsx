/*
 * How to update MoreCode in Docker, step by step, for someone who has never used a terminal: save a
 * backup, open a terminal, paste one line, open the new address. The page works without its server
 * once it is open, so it can stay up while the line replaces it. Or it gives what to tell an AI agent.
 */
import { useEffect, useId, useRef, useState } from "react";
import { useApi } from "../api/context";
import { CopyBlock } from "../screens/settings/Agents";
import { saveBackup } from "../screens/settings/backup";
import { Markdown } from "../screens/workspace/Markdown";
import { agentPrompt, localPort, SYSTEMS, systemOf, updateLine } from "./dockerGuide";
import { DOCKER_README, type Release } from "./release";
import "./UpdateGuide.css";

function BackupStep() {
  const api = useApi();
  const [saving, setSaving] = useState(false);
  const [said, setSaid] = useState<{ failed: boolean; text: string } | null>(null);
  const save = async () => {
    setSaving(true);
    setSaid(null);
    try {
      const saved = await saveBackup(api, null);
      if (saved.kind === "saved") {
        setSaid({ failed: false, text: `Saved as ${saved.where}, in your downloads.` });
      }
    } catch (error) {
      const why = error instanceof Error ? error.message : String(error);
      setSaid({ failed: true, text: `The backup was not saved: ${why}` });
    } finally {
      setSaving(false);
    }
  };
  return (
    <li>
      <h3>Save a backup</h3>
      <p>Updating keeps your progress. This is a spare copy, in case something goes wrong.</p>
      <button type="button" className="mc-button" disabled={saving} onClick={() => void save()}>
        {saving ? "Saving…" : "Save a backup"}
      </button>
      {said && (
        <p
          className={said.failed ? "mc-guide-failed" : "mc-guide-done"}
          role={said.failed ? "alert" : "status"}
        >
          {said.text}
        </p>
      )}
    </li>
  );
}

function LocalSteps({ port }: { port: string }) {
  const [id, setId] = useState(() => systemOf(navigator.userAgent));
  const name = useId();
  const system = SYSTEMS.find((one) => one.id === id) ?? SYSTEMS[0];
  return (
    <ol className="mc-guide-steps">
      <BackupStep />
      <li>
        <h3>Open {system.terminal === "terminal" ? "a terminal" : system.terminal}</h3>
        <fieldset className="mc-guide-systems">
          <legend className="mc-sr-only">Your computer</legend>
          {SYSTEMS.map((one) => (
            <label key={one.id}>
              <input
                type="radio"
                name={name}
                checked={one.id === id}
                onChange={() => setId(one.id)}
              />
              <span>{one.name}</span>
            </label>
          ))}
        </fieldset>
        <p>{system.open} A window opens where you can type.</p>
      </li>
      <li>
        <h3>Paste this line</h3>
        <p>
          Copy it, click in that window, press <kbd>{system.paste}</kbd>, then{" "}
          <kbd>{system.id === "mac" ? "Return" : "Enter"}</kbd>. It downloads the new version and
          starts it, which can take a few minutes.
        </p>
        <CopyBlock text={updateLine(port)} label="Copy the line that updates MoreCode" />
        <p>Keep this page open: MoreCode stops for a moment, but these steps stay here.</p>
      </li>
      <li>
        <h3>Open the new address</h3>
        <p>
          When it is done, the window shows <q>MoreCode is serving</q> and an address. Copy the
          whole address, up to the last letter, into your browser:
        </p>
        <p className="mc-guide-address">
          <code>http://127.0.0.1:4400/?token=…</code>
        </p>
        {port !== "4400" && (
          <p>
            Yours uses another port: change <code>4400</code> to <code>{port}</code> in it.
          </p>
        )}
        <p>
          The address changes with each update, so an old bookmark stops working. You can then close
          the window and this page: MoreCode keeps running.
        </p>
      </li>
    </ol>
  );
}

export function UpdateGuide({
  running,
  release,
  onClose,
}: {
  running: string | null;
  /** The newer version, when one is known. */
  release: Release | null;
  onClose: () => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const titleId = useId();
  const port = localPort(window.location);

  useEffect(() => {
    const box = dialog.current;
    if (!box) return;
    const opener = document.activeElement;
    box.showModal();
    // Read from the top, not from the first button.
    heading.current?.focus();
    return () => {
      box.close();
      if (opener instanceof HTMLElement && opener.isConnected)
        opener.focus({ preventScroll: true });
    };
  }, []);

  return (
    <dialog
      ref={dialog}
      className="mc-guide"
      aria-labelledby={titleId}
      onCancel={(event) => {
        event.preventDefault();
        onClose();
      }}
    >
      <h2 id={titleId} ref={heading} tabIndex={-1}>
        {release ? `Update to MoreCode ${release.version}` : "How to update MoreCode"}
      </h2>
      <p>
        {running !== null && `You have MoreCode ${running}. `}
        Your solutions, history and settings stay as they are.
      </p>
      {release && (
        <details className="mc-guide-more">
          <summary>What's new in {release.version}</summary>
          {release.notes === "" ? (
            <p>This release has no notes.</p>
          ) : (
            <Markdown text={release.notes} />
          )}
          <a href={release.page} target="_blank" rel="noreferrer">
            See the release on GitHub
          </a>
        </details>
      )}
      <details className="mc-guide-more">
        <summary>Have an AI agent? Let it do the update</summary>
        <p>
          Copy this and paste it to an agent that can use the terminal of the computer MoreCode runs
          on, such as Claude Code or Codex. It saves a backup first.
        </p>
        <CopyBlock
          text={agentPrompt(release?.version ?? null, port)}
          label="Copy the instructions for an AI agent"
        />
      </details>
      {port === null ? (
        <p>
          This MoreCode runs on another computer, and is updated there. If someone else set it up,
          ask them to update it. If you did, follow{" "}
          <a href={DOCKER_README} target="_blank" rel="noreferrer">
            the Docker instructions
          </a>{" "}
          on that computer, with the options you started it with.
        </p>
      ) : (
        <>
          <LocalSteps port={port} />
          <p className="mc-guide-other">
            These steps are for MoreCode started as{" "}
            <a href={DOCKER_README} target="_blank" rel="noreferrer">
              its Docker instructions
            </a>{" "}
            say. If you chose another name or folder for it, or use Docker Compose, update it with
            your own command instead.
          </p>
        </>
      )}
      <div className="mc-guide-actions">
        <button type="button" className="mc-button" onClick={onClose}>
          Close
        </button>
      </div>
    </dialog>
  );
}
