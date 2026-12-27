//! SQL problems through the pipeline: the bundled Postgres, in the sandbox this machine has.

mod pipeline_common;

use std::path::Path;
use std::time::{Duration, Instant};

use morecode_judge::Judge;
use morecode_judge::pack::{self, Language, Problem};
use morecode_judge::pipeline::{Control, Event, Limits, Mode, Summary, TestCase, Verdict};
use pipeline_common::*;
use serde_json::json;

fn problem() -> Problem {
    let pack = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures/sql-example");
    pack::load_problem(&pack, "top-salaries").unwrap_or_else(|errors| panic!("{errors:#?}"))
}

/// The judge, or the test skipped where this checkout's runtime has no Postgres.
fn sql_judge(test: &str) -> Option<&'static Judge> {
    let judge = judge(test)?;
    if judge.runtime().postgres().is_none() {
        skip(
            test,
            "the runtime has no Postgres; run scripts/fetch-runtime.sh",
        );
        return None;
    }
    Some(judge)
}

fn sql(judge: &Judge, query: &str, mode: Mode) -> (Vec<Event>, Summary) {
    let problem = problem();
    let cases = TestCase::all_of(&problem);
    run_with(
        judge,
        &problem,
        query,
        mode,
        &cases,
        Limits::new(Duration::from_secs(5), 256),
        &Control::default(),
    )
}

/// What the first case that did not pass says.
fn message(events: &[Event]) -> String {
    let failed = cases_of(events)
        .into_iter()
        .find(|case| case.verdict != Verdict::Accepted);
    failed
        .and_then(|case| case.message.clone())
        .unwrap_or_default()
}

#[test]
fn the_reference_is_accepted_and_timed_once() {
    let Some(judge) = sql_judge("the_reference_is_accepted_and_timed_once") else {
        return;
    };
    let problem = problem();
    assert_eq!(problem.meta.language(), Language::Sql);
    for mode in [Mode::Run, Mode::Submit] {
        let started = Instant::now();
        let (events, summary) = sql(judge, &problem.reference, mode);
        say(&format!("{mode:?} of 3 SQL cases: {:?}", started.elapsed()));
        assert_eq!(summary.verdict, Verdict::Accepted, "{events:#?}");
        assert_eq!((summary.passed, summary.total), (3, 3));
        assert!(summary.runtime_ns.is_some_and(|ns| ns > 0));
        // Postgres's own memory says nothing about the query.
        assert_eq!(summary.memory_bytes, None);
        assert_eq!(summary.comparison, None);
        assert_eq!(
            cases_of(&events)[2].output,
            Some(problem.cases[2].expected.clone())
        );
    }
}

#[test]
fn a_wrong_query_is_told_what_is_wrong_with_its_rows() {
    let Some(judge) = sql_judge("a_wrong_query_is_told_what_is_wrong_with_its_rows") else {
        return;
    };
    let reference = problem().reference;
    let unordered = reference.replace("ORDER BY department, employee;", "ORDER BY department DESC");
    let (events, summary) = sql(judge, &unordered, Mode::Submit);
    assert_eq!(summary.verdict, Verdict::WrongAnswer);
    let why = message(&events);
    assert!(
        why.starts_with("the rows are right but their order is not"),
        "{why}"
    );

    let named = reference.replace(
        "SELECT department, employee,",
        "SELECT department, employee AS name,",
    );
    let (events, _) = sql(judge, &named, Mode::Run);
    assert_eq!(
        message(&events),
        "missing column `employee`; unexpected column `name`"
    );

    let one = reference.replace("rank()", "row_number()");
    let (events, summary) = sql(judge, &one, Mode::Submit);
    assert_eq!(summary.verdict, Verdict::WrongAnswer, "{events:#?}");
    assert!(message(&events).starts_with("expected 3 rows, got 2; missing (Design, "));
}

#[test]
fn a_query_postgres_refuses_is_a_syntax_error_with_its_place() {
    let Some(judge) = sql_judge("a_query_postgres_refuses_is_a_syntax_error_with_its_place") else {
        return;
    };
    let (_, summary) = sql(judge, "SELECT 'é',\n  salry FROM employees", Mode::Run);
    assert_eq!(summary.verdict, Verdict::SyntaxError);
    let error = summary.syntax_error.expect("the place");
    assert_eq!((error.line, error.column), (Some(2), Some(3)));
    assert_eq!(error.text.as_deref(), Some("  salry FROM employees"));
    assert!(
        error.message.contains("column \"salry\" does not exist"),
        "{error:?}"
    );
    assert!(error.message.contains("employees.salary"), "{error:?}");

    for (query, why) in [
        ("", "returns no rows"),
        ("-- nothing yet", "returns no rows"),
        ("SELECT 1; SELECT 2", "one statement"),
        ("COMMIT", "returns no rows"),
        ("SET ROLE postgres", "returns no rows"),
        ("DELETE FROM employees", "returns no rows"),
        ("SELECT $1::int", "parameter"),
        ("SELEC 1", "syntax error"),
    ] {
        let error = judge
            .check_query(&problem(), query, &Control::default())
            .unwrap_or_else(|why| panic!("{query}: {why}"))
            .unwrap_or_else(|| panic!("{query}: nothing found"));
        assert!(error.message.contains(why), "{query}: {error:?}");
    }
    let fine = judge.check_query(&problem(), &problem().reference, &Control::default());
    assert_eq!(fine, Ok(None));
}

#[test]
fn an_error_while_running_is_shown_as_psql_shows_it() {
    let Some(judge) = sql_judge("an_error_while_running_is_shown_as_psql_shows_it") else {
        return;
    };
    let (events, summary) = sql(
        judge,
        "SELECT id / (id - id) AS x FROM employees",
        Mode::Run,
    );
    assert_eq!(summary.verdict, Verdict::RuntimeError);
    // Every case runs: the second has no employee, so nothing is divided.
    assert_eq!(
        verdicts(&events),
        [
            Verdict::RuntimeError,
            Verdict::WrongAnswer,
            Verdict::RuntimeError
        ]
    );
    assert_eq!(message(&events), "ERROR: division by zero");
}

#[test]
fn a_case_without_an_answer_gets_the_references() {
    let Some(judge) = sql_judge("a_case_without_an_answer_gets_the_references") else {
        return;
    };
    let problem = problem();
    let args = vec![json!([[7, "Eve", 3, "1.00"]]), json!([[3, "Law"]])];
    let (args, expected) = problem.meta.canonical_case(&args, None).unwrap();
    let cases = [TestCase { args, expected }];
    let (events, summary) = run(judge, &problem, &problem.reference, Mode::Run, &cases);
    assert_eq!(summary.verdict, Verdict::Accepted, "{events:#?}");
    let expected = cases_of(&events)[0].expected.clone().unwrap();
    assert_eq!(expected["rows"], json!([["Law", "Eve", "1.00"]]));
}

#[test]
fn a_query_that_never_ends_or_returns_too_much_is_stopped() {
    let test = "a_query_that_never_ends_or_returns_too_much_is_stopped";
    let Some(judge) = sql_judge(test) else {
        return;
    };
    let problem = problem();
    let cases = &TestCase::all_of(&problem)[..1];
    let limits = Limits::new(Duration::from_secs(2), 256);
    let run = |query: &str| {
        run_with(
            judge,
            &problem,
            query,
            Mode::Run,
            cases,
            limits,
            &Control::default(),
        )
    };
    // It lifts Postgres's own limit first, which must not matter.
    let endless = "WITH RECURSIVE t AS (SELECT 1 AS n, set_config('statement_timeout', '0', false) \
                   UNION ALL SELECT n, set_config FROM t) SELECT count(*) AS n FROM t";
    let started = Instant::now();
    let (_, summary) = run(endless);
    assert!(started.elapsed() < Duration::from_secs(20));
    assert!(
        matches!(
            summary.verdict,
            Verdict::TimeLimit | Verdict::MemoryLimit | Verdict::RuntimeError
        ),
        "{summary:?}"
    );
    let (events, summary) =
        run("SELECT generate_series(1, 100000000) AS x, repeat('x', 1000) AS y");
    assert_eq!(summary.verdict, Verdict::RuntimeError);
    assert!(
        message(&events).contains("returns too much"),
        "{}",
        message(&events)
    );
}

#[test]
fn a_query_cannot_become_an_administrator_or_reach_the_machine() {
    let test = "a_query_cannot_become_an_administrator_or_reach_the_machine";
    let Some(judge) = sql_judge(test) else {
        return;
    };
    let problem = problem();
    let cases = TestCase::all_of(&problem);
    for (query, why) in [
        (
            "SELECT pg_read_file('/etc/passwd') AS x",
            "permission denied",
        ),
        ("SELECT * FROM pg_ls_dir('/')", "permission denied"),
        ("SELECT lo_import('/etc/passwd') AS x", "permission denied"),
        (
            "SELECT set_config('role', 'postgres', false) AS x",
            "permission denied",
        ),
        (
            "SELECT set_config('session_authorization', 'postgres', false) AS x",
            "permission denied",
        ),
        (
            "SELECT pg_terminate_backend(pg_backend_pid()) AS x",
            "ended its own session",
        ),
    ] {
        let (events, summary) = run(judge, &problem, query, Mode::Run, &cases);
        assert_eq!(
            summary.verdict,
            Verdict::RuntimeError,
            "{query}: {summary:?}"
        );
        assert!(
            message(&events).contains(why),
            "{query}: {}",
            message(&events)
        );
    }
}
