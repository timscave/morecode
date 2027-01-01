import { BookmarkCheck, BookmarkPlus } from "lucide-react";
import { type ReactNode, useState, useSyncExternalStore } from "react";
import type { Schemas } from "../../api/client";
import { useApi } from "../../api/context";
import { formatRuntime } from "../problems/ProblemTable";
import { hidesCpuTime } from "./Comparison";
import { customCases } from "./customCases";
import { DiffView } from "./DiffView";
import { valueLines } from "./diff";
import { compact, cut } from "./format";
import { InputTable, type Marks, RowsTable } from "./RowsTable";
import { type Answer, type Difference, difference, readAnswer, readRows } from "./rows";

type Problem = Schemas["ProblemDetail"];

/** A case of a run, live or from the history; the history keeps no stdout. */
export interface JudgedCase {
  readonly index: number;
  readonly name: string;
  readonly verdict: Schemas["Verdict"];
  readonly time_ns?: number | null;
  readonly input?: unknown;
  readonly expected?: unknown;
  readonly output?: unknown;
  readonly output_truncated?: boolean;
  readonly message: string | null;
  readonly stdout?: string;
  readonly stderr?: string | null;
}

export const isCustom = ({ name }: JudgedCase) => name.startsWith("custom:");

function Value({ label, children }: { label: string; children: string }) {
  return (
    <>
      <dt>{label}</dt>
      <dd>
        <pre>{children}</pre>
      </dd>
    </>
  );
}

/** A failing case becomes one of the user's, which every later Run includes. */
function Keep({ problem, judged, submission }: Props) {
  const api = useApi();
  const store = customCases(api, problem.slug);
  const { cases } = useSyncExternalStore(store.subscribe, store.snapshot);
  const [state, setState] = useState<"idle" | "keeping" | { readonly error: string }>("idle");
  const input = JSON.stringify(judged.input);
  const kept = cases?.some((one) => JSON.stringify(one.input) === input);

  if (isCustom(judged)) return <p className="mc-case-kept">This is one of your test cases.</p>;
  if (kept) {
    return (
      <p className="mc-case-kept">
        <BookmarkCheck aria-hidden="true" />
        Kept in your test cases. Run includes it.
      </p>
    );
  }
  const keep = async () => {
    setState("keeping");
    try {
      // From the history where there is one: the server has the values exactly.
      await store.add(
        submission === null
          ? {
              input: judged.input as unknown[],
              ...(judged.expected != null && { expected: judged.expected }),
            }
          : { submission, index: judged.index },
      );
      setState("idle");
    } catch (error) {
      setState({ error: error instanceof Error ? error.message : String(error) });
    }
  };
  return (
    <>
      <button
        type="button"
        className="mc-button mc-case-keep"
        disabled={state === "keeping"}
        onClick={() => void keep()}
      >
        <BookmarkPlus aria-hidden="true" />
        Keep as test case
      </button>
      {typeof state === "object" && (
        <p className="mc-ws-error" role="alert">
          Could not keep it: {state.error}
        </p>
      )}
    </>
  );
}

interface Props {
  problem: Problem;
  judged: JudgedCase;
  /** The history entry the case is in; `null` for a run that is not kept. */
  submission: number | null;
  /** Whether the run has ended, and with it whether `submission` is final. */
  recorded?: boolean;
  /** Whether it took the most time of a solution that costs too much. */
  slowest?: boolean;
}

/** An answer of a query, with the rows that differ marked. */
function AnswerTable({
  label,
  answer,
  of,
}: {
  label: string;
  answer: Answer;
  /** What to mark in it: the rows the other one does not have, or the first one out of place. */
  of: Marks | undefined;
}) {
  return (
    <figure className="mc-rows-figure mc-rows-judged">
      <figcaption>{label}</figcaption>
      <RowsTable label={label} columns={answer.columns} rows={answer.rows} marks={of} />
    </figure>
  );
}

/** The rows of `side` that the judge would not match with the other one's. */
function marksOf(
  found: Difference | null,
  ordered: boolean,
  side: "missing" | "unexpected",
): Marks | undefined {
  if (!found) return undefined;
  if (found[side].size > 0) return { rows: found[side], as: side };
  if (!ordered || found.misplaced === null) return undefined;
  return { rows: new Set([found.misplaced]), as: "misplaced" };
}

/** One case of an SQL problem: why it failed, the answer beside the expected one, and the tables. */
function SqlCase({
  sql,
  judged,
  children,
}: {
  judged: JudgedCase;
  sql: NonNullable<Problem["sql"]>;
  /** What can be done with the case. */
  children: ReactNode;
}) {
  const input = Array.isArray(judged.input) ? judged.input : [];
  const expected = readAnswer(judged.expected);
  const output = readAnswer(judged.output);
  const wrong = judged.verdict === "wrong_answer";
  const found = wrong && expected && output ? difference(expected, output) : null;
  const marks = (side: "missing" | "unexpected") => marksOf(found, sql.ordered, side);
  return (
    <div className="mc-case mc-case-sql">
      {judged.message && (
        <pre className={wrong ? "mc-case-why" : "mc-run-error"}>{judged.message}</pre>
      )}
      <div className="mc-rows-row">
        {output && <AnswerTable label="Your answer" answer={output} of={marks("unexpected")} />}
        {!output && judged.output_truncated && (
          <p className="mc-ws-empty">Your answer is too large to show.</p>
        )}
        {expected && <AnswerTable label="Expected" answer={expected} of={marks("missing")} />}
      </div>
      <h3 className="mc-case-tables">Tables</h3>
      <div className="mc-rows-row">
        {sql.tables.map((table, at) => (
          <InputTable key={table.name} table={table} rows={readRows(input[at])} />
        ))}
      </div>
      {judged.time_ns != null && (
        <p className="mc-ws-empty">Query time: {formatRuntime(judged.time_ns)}</p>
      )}
      {judged.verdict !== "accepted" && children && (
        <div className="mc-case-actions">{children}</div>
      )}
    </div>
  );
}

/** One case: what went in, what came out, what was expected, and what explains it. */
export function CaseView({ problem, judged, submission, recorded = true, slowest }: Props) {
  const [diff, setDiff] = useState(false);
  const failed = judged.verdict !== "accepted";
  if (problem.sql) {
    return (
      <SqlCase sql={problem.sql} judged={judged}>
        {recorded && <Keep problem={problem} judged={judged} submission={submission} />}
      </SqlCase>
    );
  }
  const input = Array.isArray(judged.input) ? judged.input : [];
  const names = problem.signature.params.map(({ name }) => name);
  const hasOutput = judged.output !== undefined && judged.output !== null;
  // A `None` that was returned is worth showing when something else was expected.
  const returned = hasOutput || judged.verdict === "wrong_answer";
  const comparable = failed && returned && judged.expected != null;
  const anyOrder = problem.checker.kind.startsWith("unordered");
  // As in the CLI: the two values explain a wrong answer, unless the problem's own checker judged
  // it, there is nothing to compare with, or it is a design problem, whose reason names the call.
  const explains =
    judged.verdict !== "wrong_answer" ||
    judged.expected == null ||
    problem.checker.kind === "custom" ||
    problem.design != null;
  return (
    <div className="mc-case">
      <dl>
        <Value label="Input">
          {input.map((value, i) => `${names[i] ?? i} = ${compact(value)}`).join("\n")}
        </Value>
        {!diff && returned && (
          <Value label={judged.output_truncated ? "Your output (cut off)" : "Your output"}>
            {judged.output_truncated ? cut(String(judged.output)) : compact(judged.output)}
          </Value>
        )}
        {!diff && judged.expected != null && (
          <Value label="Expected">{compact(judged.expected)}</Value>
        )}
        {judged.time_ns != null && (slowest || !hidesCpuTime(problem)) && (
          <Value label="CPU time">
            {`${formatRuntime(judged.time_ns)}${slowest ? ", the slowest case" : ""}`}
          </Value>
        )}
        {/* The server bounds these, and the end of a traceback says the most: nothing is cut. */}
        {judged.stdout && <Value label="Stdout">{judged.stdout}</Value>}
        {judged.stderr && <Value label="Stderr">{judged.stderr}</Value>}
        {judged.message && explains && (
          <Value label={judged.verdict === "wrong_answer" ? "Why" : "Error"}>
            {judged.message}
          </Value>
        )}
      </dl>
      {diff && comparable && (
        <DiffView
          label="Expected against your output"
          before={valueLines(judged.expected)}
          after={valueLines(judged.output ?? null)}
        />
      )}
      {diff && anyOrder && <p className="mc-ws-empty">This problem accepts any order.</p>}
      {(comparable || (failed && recorded)) && (
        <div className="mc-case-actions">
          {comparable && (
            <button
              type="button"
              className="mc-button"
              aria-pressed={diff}
              onClick={() => setDiff(!diff)}
            >
              Diff
            </button>
          )}
          {failed && recorded && <Keep problem={problem} judged={judged} submission={submission} />}
        </div>
      )}
    </div>
  );
}
