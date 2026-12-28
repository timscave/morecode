import { type ReactNode, useSyncExternalStore } from "react";
import { Link } from "react-router";
import {
  ALGORITHMS,
  learnPath,
  lessonPath,
  PROBLEMS,
  PYTHON_BASICS,
  type SubjectId,
  studyAddress,
} from "../../addresses";
import { useApi } from "../../api/context";
import { useSolveTimer } from "../../shell/SolveTimer";
import { Loading } from "../../shell/states";
import { formatTime, shownSeconds } from "../../solveTimer";
import { hasTopicIcon, TopicIcon } from "../../topics/TopicIcon";
import { DIFFICULTIES } from "../problems/filters";
import { problemPath } from "../problems/ProblemTable";
import { type HalfDone, useHalfDone } from "./halfDone";
import {
  currentTopic,
  firstStart,
  lessonWords,
  nextProblem,
  type Path,
  type PathItem,
  type PickUpState,
  pickUpState,
  readTime,
  share,
} from "./model";
import { savedDay } from "./words";

/** The card's heading and its body, as each state makes them. */
interface Card {
  readonly heading: string;
  /** The topic whose drawing is the tile: none for a topic with no drawing, or one not to be given away (""). */
  readonly icon?: string;
  readonly name?: string;
  /** The words under the name. */
  readonly words: string;
  /** The topic whose share solved is drawn as a bar: not for one with no problems. */
  readonly bar?: PathItem;
  readonly buttons: ReactNode;
}

/**
 * The lesson Open lesson leads to beside Continue: the problem's own topic's, or, while its topics
 * are hidden (its topic is not to be given away), the path's current one. None without parts.
 */
function lessonOf(half: HalfDone, path: Path | undefined): PathItem | undefined {
  if (!path) return undefined;
  const { slug, topics_hidden } = half.problem;
  const own = topics_hidden
    ? undefined
    : path.topics.find((topic) => topic.problems.some((problem) => problem.slug === slug));
  const topic = own ?? currentTopic(path) ?? undefined;
  return topic && topic.lesson.parts.length > 0 ? topic : undefined;
}

/** The seconds on the problem's clock while the timer holds it for the reader's return; else 0. */
function useClockOf(slug: string): number {
  const timer = useSolveTimer();
  const state = useSyncExternalStore(timer.subscribe, timer.snapshot);
  return state.pausedFrom === slug ? shownSeconds(state) : 0;
}

/**
 * The problem left half done (B2): "Continue <title>", with its difficulty, its topic, its kept
 * draft and the time on its clock, and Continue beside Open lesson.
 */
function continueCard(half: HalfDone, path: Path | undefined, clock: number, main: string): Card {
  const { problem, draftSavedAt } = half;
  const [topic] = problem.topics_hidden ? [] : problem.topics;
  const lesson = lessonOf(half, path);
  return {
    heading: "Pick up where you left off",
    icon: topic ?? "",
    name: `Continue ${problem.title}`,
    words: [
      DIFFICULTIES[problem.difficulty],
      topic,
      draftSavedAt !== null && `your draft from ${savedDay(draftSavedAt)} is kept`,
      clock > 0 && `${formatTime(clock)} on its clock`,
    ]
      .filter(Boolean)
      .join(" · "),
    buttons: (
      <>
        {lesson && (
          <Link className="mc-button" to={lessonPath(lesson.slug, undefined, problem.subject)}>
            Open lesson
          </Link>
        )}
        <Link className={main} to={half.to} aria-label={`Continue ${problem.title}`}>
          Continue
        </Link>
      </>
    ),
  };
}

/**
 * The card for where the learner stands on the path, from `pickUpState`. Every state gives its own
 * heading, words and buttons, and at most one primary button: `main` is the primary's class, or the
 * plain button's while the screen's own primary, Start review, is on the page.
 */
function pathCard(state: PickUpState, main: string): Card {
  if (state.kind === "done") {
    return {
      heading: "Pick up where you left off",
      words: "Every topic on the path is done.",
      buttons: (
        <Link className={main} to={PROBLEMS}>
          Browse problems
        </Link>
      ),
    };
  }
  const { topic } = state;
  const lesson = topic.lesson.parts.length > 0;
  const next = nextProblem(topic);
  if (state.kind === "start") {
    // A first start reads the first lesson; with no lesson, the first problem is the way in.
    return {
      heading: "Start here",
      icon: topic.name,
      name: topic.name,
      words: [topic.group, readTime(topic)].filter(Boolean).join(" · "),
      bar: topic.total > 0 ? topic : undefined,
      buttons: lesson ? (
        <Link className={main} to={lessonPath(topic.slug)}>
          Read {topic.name}
        </Link>
      ) : (
        next && (
          <Link className={main} to={problemPath(next.slug)}>
            Solve {next.title}
          </Link>
        )
      ),
    };
  }
  return {
    heading: "Pick up where you left off",
    icon: topic.name,
    name: topic.name,
    words: [
      lessonWords(topic),
      topic.total > 0 ? `${topic.solved} of ${topic.total} problems solved` : null,
    ]
      .filter(Boolean)
      .join(" · "),
    bar: topic.total > 0 ? topic : undefined,
    buttons: (
      <>
        {lesson && (
          <Link className="mc-button" to={lessonPath(topic.slug)}>
            Open lesson
          </Link>
        )}
        {next && (
          <Link className={main} to={problemPath(next.slug)}>
            Solve {next.title}
          </Link>
        )}
      </>
    ),
  };
}

/** The path of a subject other than Algorithms, with the name the server says (S13). */
export interface SubjectPath {
  readonly subject: SubjectId;
  readonly name: string;
  readonly path: Path;
}

/**
 * The card of a subject other than Algorithms (S13), when its current topic is half done: "Continue
 * Caching", "System design · 1 of 4 lesson parts read · 6 of 14 cards known", Open lesson and Study
 * (its due cards, or every card when none is due). SQL's has its problems instead: "SQL · lesson
 * read · 2 of 7 problems solved" and the next one to solve. None when nothing there is started.
 */
function subjectCard({ subject, name, path }: SubjectPath, main: string): Card | null {
  const topic = currentTopic(path);
  if (topic?.state !== "in_progress") return null;
  const due = topic.due;
  const next = nextProblem(topic);
  return {
    heading: "Pick up where you left off",
    name: `Continue ${topic.name}`,
    words: [
      name,
      lessonWords(topic),
      topic.total > 0 ? `${topic.solved} of ${topic.total} problems solved` : null,
      topic.cards > 0 ? `${topic.known} of ${topic.cards} cards known` : null,
    ]
      .filter(Boolean)
      .join(" · "),
    buttons: (
      <>
        {topic.lesson.parts.length > 0 && (
          <Link className="mc-button" to={lessonPath(topic.slug, undefined, subject)}>
            Open lesson
          </Link>
        )}
        {next && (
          <Link className={main} to={problemPath(next.slug)}>
            Solve {next.title}
          </Link>
        )}
        {topic.cards > 0 && (
          <Link
            className={next ? "mc-button" : main}
            to={studyAddress(subject, topic.slug, due > 0 ? undefined : { all: true })}
          >
            {due > 0 ? `Study ${due} ${due === 1 ? "card" : "cards"}` : "Study cards"}
          </Link>
        )}
      </>
    ),
  };
}

/** One card of Pick up: its tile (only for a topic with a drawing), its name and words, its bar and its buttons. */
function CardView({ card }: { card: Card }) {
  return (
    <div className="mc-today-pick">
      {card.icon !== undefined && hasTopicIcon(card.icon) && (
        <span className="mc-today-tile" aria-hidden="true">
          <TopicIcon topic={card.icon} size={20} />
        </span>
      )}
      <div className="mc-today-pick-text">
        {card.name && <p className="mc-today-pick-name">{card.name}</p>}
        <p className="mc-today-pick-line">{card.words}</p>
        {card.bar && (
          <div
            className="mc-today-bar mc-today-bar-action"
            role="progressbar"
            aria-label={`${card.bar.name}: problems solved`}
            aria-valuemin={0}
            aria-valuemax={card.bar.total}
            aria-valuenow={card.bar.solved}
          >
            <i style={{ width: `${share(card.bar.solved, card.bar.total)}%` }} />
          </div>
        )}
      </div>
      <div className="mc-today-pick-buttons">{card.buttons}</div>
    </div>
  );
}

/**
 * Where to pick up. The problem left half done, when there is one (B2), as Continue. Otherwise the
 * topic the path is on: where it stands, a bar of its share solved, a way into its lesson and its
 * next problem that is not solved; on a first start it is "Start here" with the first lesson; once
 * every topic is done it says so. Under Start here is the way to Python basics, for somebody new to
 * the language. `primary` is whether its main button is the screen's one primary:
 * not while something is due, as Start review is then.
 */
export function PickUp({
  path,
  others = [],
  primary,
}: {
  path: Path;
  /** The paths of the other subjects (S13): a card each under the first. */
  others?: readonly SubjectPath[];
  primary: boolean;
}) {
  const half = useHalfDone(useApi());
  const clock = useClockOf(half.status === "ready" ? half.halfDone.problem.slug : "");
  const state = pickUpState(path);
  const main = primary ? "mc-button mc-button-primary" : "mc-button";
  const section = (heading: string, children: ReactNode) => (
    <section className="mc-today-pick-section" aria-labelledby="mc-today-pick">
      <h2 id="mc-today-pick" className="mc-today-section-title">
        {heading}
      </h2>
      {children}
    </section>
  );
  if (half.status === "loading") {
    return section("Pick up where you left off", <Loading label="Loading where you left off…" />);
  }
  // By subject, as two of them may have a topic of the same name.
  const cards: [string, Card][] = [];
  // The problem left half done is its own subject's card, and the first.
  const halfOf = half.status === "ready" ? half.halfDone.problem.subject : undefined;
  if (half.status === "ready" && halfOf !== undefined) {
    const own = halfOf === ALGORITHMS ? path : others.find((one) => one.subject === halfOf)?.path;
    cards.push([halfOf, continueCard(half.halfDone, own, clock, main)]);
  }
  // Beside another subject's problem, Algorithms has a card only once it is started.
  const beside = halfOf !== undefined && halfOf !== ALGORITHMS && state?.kind === "next";
  if (state && (halfOf === undefined || beside)) {
    cards.push([ALGORITHMS, pathCard(state, beside ? "mc-button" : main)]);
  }
  for (const other of others) {
    if (other.subject === halfOf) continue;
    // The one primary button is the first card's: a later one has it only when it is alone.
    const next = subjectCard(other, cards.length === 0 ? main : "mc-button");
    if (next) cards.push([other.subject, next]);
  }
  const [first] = cards;
  if (!first) return null;
  // Somebody new to Python has a way in beside Start here, until either subject is started.
  const basics = others.find((one) => one.subject === PYTHON_BASICS && firstStart(one.path));
  const fresh = state?.kind === "start" && halfOf === undefined;
  if (cards.length === 1) {
    return section(
      first[1].heading,
      <>
        <CardView card={first[1]} />
        {fresh && basics && (
          <p className="mc-today-new">
            New to Python? <Link to={learnPath(PYTHON_BASICS)}>Start with {basics.name}</Link>
          </p>
        )}
      </>,
    );
  }
  return section(
    first[1].heading,
    <div className="mc-today-pick-list">
      {cards.map(([subject, one]) => (
        <CardView key={subject} card={one} />
      ))}
    </div>,
  );
}
