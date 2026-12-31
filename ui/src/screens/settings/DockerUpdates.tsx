import type { DockerUpdates as Updates } from "../../shell/dockerUpdates";
import { Row, Section } from "./parts";

/** The sentence under the section. */
function line({ on, checking, problem, found, checkedAt }: Updates): string {
  if (!on) return "Updates are off. MoreCode does not go online for them.";
  if (checking) return "Checking for a newer version…";
  if (problem !== null) return `The check failed: ${problem}`;
  if (found) return `MoreCode ${found.version} is available.`;
  return checkedAt === null ? "Not checked yet." : "Up to date.";
}

/**
 * The Updates section in Docker, where nothing updates itself: the switch, Check now, and the guide
 * that says how to update by hand, there whether or not a newer version is known.
 */
export function DockerUpdates({ updates }: { updates: Updates }) {
  const { running, on, checkedAt, checking, found } = updates;
  return (
    <Section id="updates" title="Updates">
      <Row
        id="settings-updates-toggle"
        title="Look for updates"
        note="This browser asks GitHub for a newer version every few hours. Off, MoreCode never goes online."
      >
        <input
          type="checkbox"
          role="switch"
          className="mc-settings-switch-input"
          aria-labelledby="settings-updates-toggle"
          aria-describedby="settings-updates-toggle-note"
          checked={on}
          aria-checked={on}
          onChange={(event) => updates.setOn(event.currentTarget.checked)}
        />
      </Row>
      {on && (
        <Row
          id="settings-check"
          title="MoreCode up to date?"
          note={
            <>
              {running !== null && `Version ${running}. `}
              Last checked {checkedAt === null ? "not yet" : new Date(checkedAt).toLocaleString()}.
            </>
          }
        >
          <button type="button" className="mc-button" disabled={checking} onClick={updates.check}>
            {checking ? "Checking…" : "Check now"}
          </button>
        </Row>
      )}
      <Row
        id="settings-update-guide"
        title="How to update"
        note="Step by step, with one line to copy and paste. Your progress is kept."
      >
        <button
          type="button"
          className={found ? "mc-button mc-button-primary" : "mc-button"}
          aria-describedby="settings-update-guide-note"
          onClick={updates.openGuide}
        >
          Show me how
        </button>
      </Row>
      <p className="mc-settings-summary" role="status">
        {line(updates)}
      </p>
    </Section>
  );
}
