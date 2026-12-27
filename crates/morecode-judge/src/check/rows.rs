//! Comparing a query's rows with the expected ones, and saying in SQL's words what differs.
//!
//! Columns are matched by name, in any order. Rows are a multiset unless their order counts.
//! Values compare by what they are and not by how they are written: `98`, `98.00` and `9.8e1` are
//! one number, a `double precision` may be off by its rounding, and a timestamp at midnight is its
//! date, so `date_trunc('month', d)` needs no cast. `NULL` equals only `NULL`.

use std::cmp::Ordering;

use serde_json::Value as Json;

use crate::pack::{is_date, is_decimal};

/// How far apart two numbers may be when one is a float: `avg` and `sum` of floats depend on the
/// order the rows were added in.
const RELATIVE: f64 = 1e-9;

/// `None` when `output` answers as `expected` does, or why it does not. Both are
/// `{"columns": […], "rows": [[…], …]}`.
pub(super) fn rows(expected: &Json, output: &Json, ordered: bool) -> Option<String> {
    let (Some(wanted), Some(got)) = (Answer::read(expected), Answer::read(output)) else {
        return Some("the answer is not a table of rows".to_owned());
    };
    let mut order = Vec::new();
    let mut missing = Vec::new();
    for column in &wanted.columns {
        match got.columns.iter().position(|c| c == column) {
            Some(at) => order.push(at),
            None => missing.push(*column),
        }
    }
    let extra: Vec<&str> = got
        .columns
        .iter()
        .enumerate()
        .filter(|(at, _)| !order.contains(at))
        .map(|(_, column)| *column)
        .collect();
    if !missing.is_empty() || !extra.is_empty() {
        return Some(columns_differ(&missing, &extra));
    }

    let rows: Vec<Vec<&Json>> = got
        .rows
        .iter()
        .map(|row| order.iter().filter_map(|&at| row.get(at)).collect())
        .collect();
    let wanted_rows: Vec<Vec<&Json>> = wanted.rows.iter().map(|row| row.iter().collect()).collect();
    let first_out_of_place = wanted_rows
        .iter()
        .zip(&rows)
        .position(|(a, b)| !same_row(a, b));
    if wanted_rows.len() == rows.len() && first_out_of_place.is_none() {
        return None;
    }
    let (absent, unexpected) = unmatched(&wanted_rows, &rows);
    if absent.is_empty() && unexpected.is_empty() {
        let at = first_out_of_place.filter(|_| ordered)?;
        return Some(format!(
            "the rows are right but their order is not: row {} should be {}, not {}",
            at + 1,
            show(&wanted_rows[at]),
            show(&rows[at])
        ));
    }
    let mut parts = Vec::new();
    if wanted_rows.len() != rows.len() {
        parts.push(format!(
            "expected {}, got {}",
            count(wanted_rows.len()),
            rows.len()
        ));
    }
    for (what, rows) in [("missing", &absent), ("unexpected", &unexpected)] {
        match rows.as_slice() {
            [] => {}
            [row] => parts.push(format!("{what} {}", show(row))),
            [row, ..] => parts.push(format!(
                "{} {what}, such as {}",
                count(rows.len()),
                show(row)
            )),
        }
    }
    Some(parts.join("; "))
}

fn columns_differ(missing: &[&str], extra: &[&str]) -> String {
    let list = |names: &[&str]| {
        let quoted: Vec<String> = names.iter().map(|name| format!("`{name}`")).collect();
        let word = if names.len() == 1 {
            "column"
        } else {
            "columns"
        };
        format!("{word} {}", quoted.join(", "))
    };
    match (missing, extra) {
        ([], extra) => format!("unexpected {}", list(extra)),
        (missing, []) => format!("missing {}", list(missing)),
        (missing, extra) => format!("missing {}; unexpected {}", list(missing), list(extra)),
    }
}

struct Answer<'a> {
    columns: Vec<&'a str>,
    rows: Vec<&'a Vec<Json>>,
}

impl<'a> Answer<'a> {
    fn read(json: &'a Json) -> Option<Self> {
        let list = |key: &str| json.get(key)?.as_array();
        Some(Self {
            columns: list("columns")?
                .iter()
                .map(Json::as_str)
                .collect::<Option<_>>()?,
            rows: list("rows")?
                .iter()
                .map(Json::as_array)
                .collect::<Option<_>>()?,
        })
    }
}

/// The rows of each side that have no equal left on the other.
///
/// Rows are sorted and walked together. Only floats can be equal without being the same, and they
/// sort next to each other, but a column after one may then sort differently: what the walk leaves
/// is matched once more, each with each.
fn unmatched<'a, 'b>(
    wanted: &[Vec<&'a Json>],
    got: &[Vec<&'b Json>],
) -> (Vec<Vec<&'a Json>>, Vec<Vec<&'b Json>>) {
    let (mut a, mut b) = (wanted.to_vec(), got.to_vec());
    a.sort_by(|x, y| order_rows(x, y));
    b.sort_by(|x, y| order_rows(x, y));
    let (mut absent, mut unexpected) = (Vec::new(), Vec::new());
    let (mut a, mut b) = (a.into_iter().peekable(), b.into_iter().peekable());
    loop {
        match (a.peek(), b.peek()) {
            (Some(x), Some(y)) if same_row(x, y) => {
                a.next();
                b.next();
            }
            (Some(x), Some(y)) if order_rows(x, y).is_lt() => absent.extend(a.next()),
            (_, Some(_)) => unexpected.extend(b.next()),
            (Some(_), None) => absent.extend(a.next()),
            (None, None) => break,
        }
    }
    // Bounded: past this many the answer is wrong whatever pairs up.
    if absent.len() <= 1000 && unexpected.len() <= 1000 {
        absent.retain(|row| {
            let twin = unexpected.iter().position(|other| same_row(row, other));
            twin.map(|at| unexpected.swap_remove(at)).is_none()
        });
        unexpected.sort_by(|x, y| order_rows(x, y));
    }
    (absent, unexpected)
}

fn same_row(a: &[&Json], b: &[&Json]) -> bool {
    a.len() == b.len() && a.iter().zip(b).all(|(a, b)| same(a, b))
}

fn order_rows(a: &[&Json], b: &[&Json]) -> Ordering {
    a.iter()
        .zip(b)
        .map(|(a, b)| Value::of(a).order(&Value::of(b)))
        .find(|o| o.is_ne())
        .unwrap_or(Ordering::Equal)
}

fn same(a: &Json, b: &Json) -> bool {
    if a == b {
        return true;
    }
    // Rounding is a float's alone: two integers or two numerics are equal or they are not.
    let float = |json: &Json| json.as_number().is_some_and(serde_json::Number::is_f64);
    if (float(a) || float(b))
        && let (Some(x), Some(y)) = (number(a), number(b))
    {
        return (x - y).abs() <= RELATIVE * x.abs().max(y.abs());
    }
    Value::of(a).order(&Value::of(b)).is_eq()
}

fn number(json: &Json) -> Option<f64> {
    match json {
        Json::Number(n) => n.as_f64(),
        Json::String(text) if is_decimal(text) => text.parse().ok(),
        _ => None,
    }
}

/// A value as it is compared.
enum Value<'a> {
    Null,
    Bool(bool),
    /// An exact number: its sign, its digits before the point without leading zeros, and those
    /// after it without trailing ones.
    Exact(bool, String, String),
    Float(f64),
    Text(&'a str),
    Other(String),
}

impl<'a> Value<'a> {
    fn of(json: &'a Json) -> Self {
        match json {
            Json::Null => Value::Null,
            Json::Bool(b) => Value::Bool(*b),
            Json::Number(n) if n.is_f64() => Value::Float(n.as_f64().unwrap_or(f64::NAN)),
            Json::Number(n) => Self::exact(&n.to_string()),
            Json::String(text) if is_decimal(text) => Self::exact(text),
            Json::String(text) => Value::Text(at_midnight(text)),
            other => Value::Other(other.to_string()),
        }
    }

    fn exact(text: &str) -> Self {
        let digits = text.strip_prefix('-').unwrap_or(text);
        let (whole, part) = digits.split_once('.').unwrap_or((digits, ""));
        let whole = whole.trim_start_matches('0').to_owned();
        let part = part.trim_end_matches('0').to_owned();
        let negative = digits.len() < text.len() && !(whole.is_empty() && part.is_empty());
        Value::Exact(negative, whole, part)
    }

    fn float(&self) -> Option<f64> {
        match self {
            Value::Float(x) => Some(*x),
            Value::Exact(negative, whole, part) => {
                let size: f64 = format!("0{whole}.{part}0").parse().ok()?;
                Some(if *negative { -size } else { size })
            }
            _ => None,
        }
    }

    fn rank(&self) -> u8 {
        match self {
            Value::Null => 0,
            Value::Bool(_) => 1,
            Value::Exact(..) | Value::Float(_) => 2,
            Value::Text(_) => 3,
            Value::Other(_) => 4,
        }
    }

    fn order(&self, other: &Self) -> Ordering {
        match (self, other) {
            (Value::Bool(a), Value::Bool(b)) => a.cmp(b),
            (Value::Exact(minus_a, whole_a, part_a), Value::Exact(minus_b, whole_b, part_b)) => {
                let size = whole_a
                    .len()
                    .cmp(&whole_b.len())
                    .then_with(|| whole_a.cmp(whole_b))
                    .then_with(|| part_a.cmp(part_b));
                match (minus_a, minus_b) {
                    (false, false) => size,
                    (true, true) => size.reverse(),
                    (true, false) => Ordering::Less,
                    (false, true) => Ordering::Greater,
                }
            }
            (Value::Text(a), Value::Text(b)) => a.cmp(b),
            (Value::Other(a), Value::Other(b)) => a.cmp(b),
            _ => match (self.float(), other.float()) {
                (Some(a), Some(b)) => a.total_cmp(&b),
                _ => self.rank().cmp(&other.rank()),
            },
        }
    }
}

/// `2026-03-01` for `2026-03-01 00:00:00`, with or without `+00`; any other text as it is.
fn at_midnight(text: &str) -> &str {
    let bare = text.strip_suffix("+00").unwrap_or(text);
    match bare.strip_suffix(" 00:00:00") {
        Some(date) if is_date(date) => date,
        _ => text,
    }
}

fn count(n: usize) -> String {
    format!("{n} row{}", if n == 1 { "" } else { "s" })
}

/// `(1, Ana, NULL)`, cut short when long.
fn show(row: &[&Json]) -> String {
    let values: Vec<String> = row
        .iter()
        .map(|value| match value {
            Json::Null => "NULL".to_owned(),
            Json::String(text) if text.is_empty() => "''".to_owned(),
            Json::String(text) => text.clone(),
            Json::Object(_) => value["float"].as_str().unwrap_or("?").to_owned(),
            other => other.to_string(),
        })
        .collect();
    super::shorten(&format!("({})", values.join(", ")), 120)
}

#[cfg(test)]
mod tests {
    use serde_json::json;

    use super::*;

    fn table(columns: &[&str], rows: Json) -> Json {
        json!({ "columns": columns, "rows": rows })
    }

    fn free(expected: Json, output: Json) -> Option<String> {
        rows(
            &table(&["a", "b"], expected),
            &table(&["a", "b"], output),
            false,
        )
    }

    #[test]
    fn equal_values_are_equal_however_they_are_written() {
        for (a, b) in [
            (json!(98), json!("98.00")),
            (json!("98.0"), json!("98.000")),
            (json!("0.50"), json!(0.5)),
            (json!("-0.0"), json!(0)),
            (json!(0.1), json!(0.100_000_000_000_01)),
            (json!("2026-03-01"), json!("2026-03-01 00:00:00")),
            (json!("2026-03-01"), json!("2026-03-01 00:00:00+00")),
            (json!(null), json!(null)),
            (json!({"float": "NaN"}), json!({"float": "NaN"})),
        ] {
            assert!(same(&a, &b) && same(&b, &a), "{a} {b}");
        }
    }

    #[test]
    fn different_values_are_not() {
        for (a, b) in [
            (json!(98), json!("98.01")),
            (json!("0.33"), json!("0.3333333333333333")),
            (
                json!(9_007_199_254_740_993_i64),
                json!(9_007_199_254_740_992_i64),
            ),
            (json!(1), json!(-1)),
            (json!(null), json!(0)),
            (json!(null), json!("")),
            (json!(true), json!(1)),
            (json!("2026-03-01"), json!("2026-03-01 08:00:00")),
            (json!("ana"), json!("Ana")),
        ] {
            assert!(!same(&a, &b) && !same(&b, &a), "{a} {b}");
        }
    }

    #[test]
    fn rows_are_a_multiset_unless_ordered() {
        let (one, two) = (json!([[1, "x"], [2, "y"]]), json!([[2, "y"], [1, "x"]]));
        assert_eq!(free(one.clone(), two.clone()), None);
        let (one, two) = (table(&["a", "b"], one), table(&["a", "b"], two));
        assert_eq!(
            rows(&one, &two, true).unwrap(),
            "the rows are right but their order is not: row 1 should be (1, x), not (2, y)"
        );
        assert_eq!(rows(&one, &one, true), None);
        assert_eq!(
            free(json!([[1, "x"]]), json!([[1, "x"], [1, "x"]])).unwrap(),
            "expected 1 row, got 2; unexpected (1, x)"
        );
    }

    #[test]
    fn what_is_missing_and_what_is_extra_is_named() {
        assert_eq!(
            free(json!([[1, "x"], [2, null], [3, ""]]), json!([[4, "z"]])).unwrap(),
            "expected 3 rows, got 1; 3 rows missing, such as (1, x); unexpected (4, z)"
        );
        assert_eq!(free(json!([]), json!([])), None);
    }

    #[test]
    fn columns_are_matched_by_name() {
        let wanted = table(&["a", "b"], json!([[1, "x"]]));
        assert_eq!(
            rows(&wanted, &table(&["b", "a"], json!([["x", 1]])), true),
            None
        );
        let why = |columns: &[&str]| rows(&wanted, &table(columns, json!([])), false).unwrap();
        assert_eq!(why(&["a"]), "missing column `b`");
        assert_eq!(why(&["a", "b", "c", "a"]), "unexpected columns `c`, `a`");
        assert_eq!(
            why(&["a", "?column?"]),
            "missing column `b`; unexpected column `?column?`"
        );
    }

    #[test]
    fn floats_pair_up_even_when_what_follows_sorts_the_other_way() {
        let near = 1.0 + 1e-13;
        assert_eq!(
            free(
                json!([[1.0, "b"], [near, "a"]]),
                json!([[1.0, "a"], [near, "b"]])
            ),
            None
        );
    }
}
