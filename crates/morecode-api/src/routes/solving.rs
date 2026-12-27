//! The editor's side: drafts, and lint and format, which are ruff (#17); an SQL problem's query is
//! checked by Postgres.

use axum::Json;
use axum::extract::State;
use morecode_core::{progress, reviews};
use morecode_judge::harness::SyntaxError;
use morecode_judge::pipeline::Control;
use morecode_judge::ruff;
use serde::{Deserialize, Serialize};
use utoipa::ToSchema;

use crate::error::{ApiError, ApiJson, ApiPath, Failures};
use crate::state::AppState;

/// What the editor shows for a problem.
#[derive(Serialize, ToSchema)]
pub(crate) struct Draft {
    code: String,
    /// When the draft was saved, in milliseconds since the Unix epoch; `null` when this is the
    /// problem's starter code.
    #[schema(required = true)]
    saved_at: Option<i64>,
}

impl From<progress::EditorCode> for Draft {
    fn from(of: progress::EditorCode) -> Self {
        Self {
            code: of.code,
            saved_at: of.saved_at,
        }
    }
}

#[derive(Deserialize, ToSchema)]
#[serde(deny_unknown_fields)]
pub(crate) struct NewDraft {
    code: String,
    /// First keep the draft this replaces in `/api/not-run`, if it was never run: for code that
    /// takes the place of what the user typed.
    #[serde(default)]
    keep_current: bool,
}

#[derive(Deserialize, ToSchema)]
#[serde(deny_unknown_fields)]
pub(crate) struct Code {
    code: String,
}

#[derive(Deserialize, ToSchema)]
#[serde(deny_unknown_fields)]
pub(crate) struct LintedCode {
    code: String,
    /// The problem the code is for. An SQL problem's is checked by Postgres against its tables;
    /// any other's, and code with no problem, is Python.
    #[serde(default)]
    slug: Option<String>,
}

fn load(app: &crate::state::App, slug: &str) -> Result<Draft, ApiError> {
    let catalog = app.catalog();
    // A draft outlives its problem in the store; the routes serve only problems there are.
    if !catalog.contains(slug) {
        return Err(ApiError::unknown_problem(slug));
    }
    let code = app
        .store(|store| progress::load_draft(store, &catalog, slug))?
        .ok_or_else(|| ApiError::unknown_problem(slug))?;
    Ok(code.into())
}

#[utoipa::path(
    get, path = "/api/drafts/{slug}", operation_id = "getDraft", tag = "drafts",
    summary = "Read the draft of a problem, or its starter code",
    params(("slug" = String, Path)),
    responses((status = 200, description = "The code", body = Draft), Failures),
)]
pub(crate) async fn get_draft(
    State(state): State<AppState>,
    ApiPath(slug): ApiPath<String>,
) -> Result<Json<Draft>, ApiError> {
    let draft = state.blocking(move |app| load(app, &slug)).await?;
    Ok(Json(draft))
}

#[utoipa::path(
    put, path = "/api/drafts/{slug}", operation_id = "saveDraft", tag = "drafts",
    summary = "Save the draft of a problem",
    params(("slug" = String, Path)),
    request_body = NewDraft,
    responses((status = 200, description = "The saved draft", body = Draft), Failures),
)]
pub(crate) async fn save_draft(
    State(state): State<AppState>,
    ApiPath(slug): ApiPath<String>,
    ApiJson(body): ApiJson<NewDraft>,
) -> Result<Json<Draft>, ApiError> {
    let draft = state
        .blocking(move |app| {
            app.require(&slug)?;
            let catalog = app.catalog();
            let language = catalog.language(&slug);
            if body.keep_current {
                app.store(|store| reviews::replace_draft(store, &catalog, &slug, &body.code))?;
            } else {
                app.store(|store| progress::save_draft(store, &slug, language, &body.code))?;
            }
            drop(catalog);
            load(app, &slug)
        })
        .await?;
    Ok(Json(draft))
}

#[utoipa::path(
    delete, path = "/api/drafts/{slug}", operation_id = "resetDraft", tag = "drafts",
    summary = "Throw the draft away and go back to the starter code",
    params(("slug" = String, Path)),
    responses((status = 200, description = "The starter code", body = Draft), Failures),
)]
pub(crate) async fn reset_draft(
    State(state): State<AppState>,
    ApiPath(slug): ApiPath<String>,
) -> Result<Json<Draft>, ApiError> {
    let draft = state
        .blocking(move |app| {
            let catalog = app.catalog();
            let starter = app
                .store(|store| progress::reset_draft(store, &catalog, &slug))?
                .ok_or_else(|| ApiError::unknown_problem(&slug))?;
            Ok(Draft {
                code: starter,
                saved_at: None,
            })
        })
        .await?;
    Ok(Json(draft))
}

/// A range of the code in UTF-16 code units, as CodeMirror counts them. `to` is exclusive.
#[derive(Serialize, ToSchema)]
pub(crate) struct Span {
    from: usize,
    to: usize,
}

/// Replaces the span with `insert`.
#[derive(Serialize, ToSchema)]
pub(crate) struct Edit {
    span: Span,
    insert: String,
}

/// A quick fix: its edits all refer to the code as it was, so apply them from the same text.
#[derive(Serialize, ToSchema)]
pub(crate) struct Fix {
    message: String,
    /// `safe`, `unsafe` or `display_only`, as ruff says.
    applicability: String,
    edits: Vec<Edit>,
}

/// One thing ruff, or Postgres, found.
#[derive(Serialize, ToSchema)]
pub(crate) struct Diagnostic {
    /// The rule, such as `F401`; `invalid-syntax` for code that does not parse; `sql` for what
    /// Postgres refuses.
    code: String,
    message: String,
    span: Span,
    /// The fix, when ruff has one.
    #[schema(required = true)]
    fix: Option<Fix>,
}

#[derive(Serialize, ToSchema)]
pub(crate) struct Lint {
    /// Everything ruff found, in its order; Postgres stops at the first thing.
    diagnostics: Vec<Diagnostic>,
}

#[derive(Serialize, ToSchema)]
pub(crate) struct Formatted {
    /// The code as `ruff format` leaves it.
    code: String,
}

impl From<ruff::Range> for Span {
    fn from(span: ruff::Range) -> Self {
        Self {
            from: span.from,
            to: span.to,
        }
    }
}

impl From<ruff::Diagnostic> for Diagnostic {
    fn from(found: ruff::Diagnostic) -> Self {
        Self {
            code: found.code,
            message: found.message,
            span: found.range.into(),
            fix: found.fix.map(|fix| Fix {
                message: fix.message,
                applicability: fix.applicability,
                edits: fix
                    .edits
                    .into_iter()
                    .map(|edit| Edit {
                        span: edit.range.into(),
                        insert: edit.insert,
                    })
                    .collect(),
            }),
        }
    }
}

/// Code that does not parse is the one refusal; every other failure of ruff is the server's.
fn ruff_error(error: ruff::Error) -> ApiError {
    match error {
        ruff::Error::Syntax(message) => ApiError::refused("syntax_error", message),
        other => ApiError::internal(other),
    }
}

/// What Postgres says of a query. One nobody has begun, only comments, is not worth an error.
fn lint_query(
    app: &crate::state::App,
    problem: &morecode_judge::pack::Problem,
    code: &str,
) -> Result<Lint, ApiError> {
    let begun = |line: &str| !line.trim().is_empty() && !line.trim_start().starts_with("--");
    if !code.lines().any(begun) {
        return Ok(Lint {
            diagnostics: Vec::new(),
        });
    }
    let found = app
        .judge
        .check_query(problem, code, &Control::default())
        .map_err(ApiError::internal)?;
    Ok(Lint {
        diagnostics: found
            .into_iter()
            .map(|error| Diagnostic {
                code: "sql".to_owned(),
                span: span_of(code, &error),
                message: error.message,
                fix: None,
            })
            .collect(),
    })
}

/// The word an error is at, or the whole code for an error without a place.
fn span_of(code: &str, error: &SyntaxError) -> Span {
    let units = |text: &str| text.encode_utf16().count();
    let (Some(line), Some(column)) = (error.line, error.column) else {
        return Span {
            from: 0,
            to: units(code),
        };
    };
    let line_at = |n: u32| n.saturating_sub(1) as usize;
    let before_line: usize = code
        .split_inclusive('\n')
        .take(line_at(line))
        .map(str::len)
        .sum();
    let rest = &code[before_line..];
    let at = rest
        .char_indices()
        .nth(line_at(column))
        .map_or(rest.len(), |(at, _)| at);
    let word = &rest[at..];
    let is_word = |c: char| c.is_alphanumeric() || c == '_';
    let length = match word.find(|c: char| !is_word(c)) {
        // Not a word: the one character.
        Some(0) => word.chars().next().map_or(0, char::len_utf8),
        Some(end) => end,
        None => word.len(),
    };
    let from = units(&code[..before_line + at]);
    Span {
        from,
        to: from + units(&word[..length]),
    }
}

#[utoipa::path(
    post, path = "/api/lint", operation_id = "lintCode", tag = "drafts",
    summary = "Lint code: Python with ruff, with the fixes it offers; an SQL problem's with Postgres",
    request_body = LintedCode,
    responses((status = 200, description = "What was found", body = Lint), Failures),
)]
pub(crate) async fn lint(
    State(state): State<AppState>,
    ApiJson(body): ApiJson<LintedCode>,
) -> Result<Json<Lint>, ApiError> {
    let lint = state
        .blocking(move |app| {
            if let Some(slug) = &body.slug {
                let problem = app
                    .catalog()
                    .problem(slug)?
                    .ok_or_else(|| ApiError::unknown_problem(slug))?;
                if problem.meta.sql.is_some() {
                    return lint_query(app, &problem, &body.code);
                }
            }
            let found = ruff::check(app.judge.runtime(), &body.code).map_err(ruff_error)?;
            Ok(Lint {
                diagnostics: found.into_iter().map(Diagnostic::from).collect(),
            })
        })
        .await?;
    Ok(Json(lint))
}

#[utoipa::path(
    post, path = "/api/format", operation_id = "formatCode", tag = "drafts",
    summary = "Format Python code with ruff",
    request_body = Code,
    responses(
        (status = 200, description = "The formatted code", body = Formatted),
        Failures,
    ),
)]
pub(crate) async fn format(
    State(state): State<AppState>,
    ApiJson(body): ApiJson<Code>,
) -> Result<Json<Formatted>, ApiError> {
    let formatted = state
        .blocking(move |app| {
            let code = ruff::format(app.judge.runtime(), &body.code).map_err(ruff_error)?;
            Ok(Formatted { code })
        })
        .await?;
    Ok(Json(formatted))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn error(line: u32, column: u32) -> SyntaxError {
        SyntaxError {
            type_name: "SQL error".into(),
            line: Some(line),
            column: Some(column),
            message: String::new(),
            text: None,
        }
    }

    #[test]
    fn an_error_marks_its_word_in_utf16() {
        let code = "SELECT '😀',\n  é_x + FROM t";
        let marked = |line, column| {
            let span = span_of(code, &error(line, column));
            let units: Vec<u16> = code.encode_utf16().collect();
            String::from_utf16(&units[span.from..span.to]).unwrap()
        };
        assert_eq!(marked(2, 3), "é_x");
        assert_eq!(marked(2, 7), "+");
        assert_eq!(marked(1, 8), "'");
        assert_eq!(marked(2, 99), "");
        assert_eq!(marked(9, 1), "");
    }
}
