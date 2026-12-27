//! An SQL problem (`[sql]` in `meta.toml`): the tables its query reads, and its cases' values.
//!
//! A table is a parameter: a case's `args` hold each table's rows, `[[1, "Ana"], …]`, in the order
//! of `[[sql.tables]]`, and its `expected` is `{"columns": […], "rows": [[…], …]}`. A value is JSON
//! as the harness writes it: an integer or a float is a number, a `numeric` is a string (`"12.50"`,
//! so no digit is lost), a boolean and `NULL` are themselves, and everything else is the text
//! Postgres prints (`"2026-03-01"`).

use std::collections::BTreeSet;
use std::fmt;

use serde::{Deserialize, Serialize};
use serde_json::{Value as Json, json};

/// What makes a problem an SQL problem: `meta.toml`'s `[sql]`.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Sql {
    /// Whether the order of the answer's rows counts: the statement asks for one.
    #[serde(default)]
    pub ordered: bool,
    /// The tables the query reads. A case's `args` has the rows of each, in this order.
    pub tables: Vec<SqlTable>,
}

/// One table.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SqlTable {
    /// Its name, in lowercase, so that a query need not quote it.
    pub name: String,
    pub columns: Vec<SqlColumn>,
    /// The columns of its primary key; none leaves the table without one.
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub key: Vec<String>,
}

/// One column.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SqlColumn {
    pub name: String,
    #[serde(rename = "type")]
    pub ty: SqlType,
}

/// A column's type, written as Postgres writes it.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[serde(try_from = "String", into = "String")]
pub enum SqlType {
    Smallint,
    Integer,
    Bigint,
    /// `numeric`, or `numeric(precision,scale)`.
    Numeric(Option<(u16, u16)>),
    DoublePrecision,
    Text,
    Boolean,
    Date,
    Timestamp,
    Timestamptz,
    Time,
    Interval,
}

const PLAIN: [(&str, SqlType); 12] = [
    ("smallint", SqlType::Smallint),
    ("integer", SqlType::Integer),
    ("bigint", SqlType::Bigint),
    ("numeric", SqlType::Numeric(None)),
    ("double precision", SqlType::DoublePrecision),
    ("text", SqlType::Text),
    ("boolean", SqlType::Boolean),
    ("date", SqlType::Date),
    ("timestamp", SqlType::Timestamp),
    ("timestamptz", SqlType::Timestamptz),
    ("time", SqlType::Time),
    ("interval", SqlType::Interval),
];

impl fmt::Display for SqlType {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        if let SqlType::Numeric(Some((precision, scale))) = self {
            return write!(f, "numeric({precision},{scale})");
        }
        let name = PLAIN
            .iter()
            .find(|(_, ty)| ty == self)
            .map(|(name, _)| name);
        f.write_str(name.expect("every other type is in PLAIN"))
    }
}

impl From<SqlType> for String {
    fn from(ty: SqlType) -> Self {
        ty.to_string()
    }
}

impl TryFrom<String> for SqlType {
    type Error = String;

    fn try_from(text: String) -> Result<Self, Self::Error> {
        if let Some((_, ty)) = PLAIN.iter().find(|(name, _)| *name == text) {
            return Ok(*ty);
        }
        let sized = text
            .strip_prefix("numeric(")
            .and_then(|rest| rest.strip_suffix(')'))
            .and_then(|inner| inner.split_once(','))
            .and_then(|(p, s)| Some((p.trim().parse().ok()?, s.trim().parse().ok()?)))
            .filter(|&(p, s): &(u16, u16)| (1..=1000).contains(&p) && s <= p);
        sized
            .map(|size| SqlType::Numeric(Some(size)))
            .ok_or_else(|| {
                let names: Vec<&str> = PLAIN.iter().map(|(name, _)| *name).collect();
                format!(
                    "unknown column type `{text}` (expected {} or numeric(p,s))",
                    names.join(", ")
                )
            })
    }
}

impl SqlType {
    /// `json` as a value of this type, in canonical form.
    fn canonical(self, json: &Json) -> Result<Json, String> {
        let wrong = || Err(format!("expected {self}, got {}", short(json)));
        let whole = |min: i64, max: i64| match json.as_i64() {
            Some(n) if (min..=max).contains(&n) => Ok(json.clone()),
            _ => wrong(),
        };
        match self {
            SqlType::Smallint => whole(i16::MIN.into(), i16::MAX.into()),
            SqlType::Integer => whole(i32::MIN.into(), i32::MAX.into()),
            SqlType::Bigint => whole(i64::MIN, i64::MAX),
            SqlType::Numeric(_) => match json {
                Json::Number(number) => Ok(Json::String(number.to_string())),
                Json::String(text) if is_decimal(text) => Ok(json.clone()),
                _ => wrong(),
            },
            SqlType::DoublePrecision => match json.as_f64() {
                Some(number) => Ok(json!(number)),
                None => wrong(),
            },
            SqlType::Boolean if json.is_boolean() => Ok(json.clone()),
            SqlType::Date => match json.as_str() {
                Some(text) if is_date(text) => Ok(json.clone()),
                _ => Err(format!(
                    "expected a date such as \"2026-03-01\", got {}",
                    short(json)
                )),
            },
            SqlType::Text
            | SqlType::Timestamp
            | SqlType::Timestamptz
            | SqlType::Time
            | SqlType::Interval
                if json.is_string() =>
            {
                Ok(json.clone())
            }
            _ => wrong(),
        }
    }
}

/// `-12.50`: digits, with at most one point between them.
pub(crate) fn is_decimal(text: &str) -> bool {
    let digits = text.strip_prefix('-').unwrap_or(text);
    let all = |part: &str| !part.is_empty() && part.bytes().all(|b| b.is_ascii_digit());
    match digits.split_once('.') {
        Some((whole, part)) => all(whole) && all(part),
        None => all(digits),
    }
}

/// `2026-03-01`; whether the day exists is left to Postgres.
pub(crate) fn is_date(text: &str) -> bool {
    text.len() == 10
        && text.bytes().enumerate().all(|(i, b)| match i {
            4 | 7 => b == b'-',
            _ => b.is_ascii_digit(),
        })
}

fn short(json: &Json) -> String {
    let text = json.to_string();
    match text.char_indices().nth(60) {
        Some((at, _)) => format!("{}…", &text[..at]),
        None => text,
    }
}

/// A name a query can write without quotes, unless it is a word of SQL's.
fn is_name(name: &str) -> bool {
    name.len() <= 63
        && name
            .bytes()
            .enumerate()
            .all(|(i, b)| b == b'_' || b.is_ascii_lowercase() || (i > 0 && b.is_ascii_digit()))
        && !name.is_empty()
}

impl Sql {
    /// Every rule `[sql]` breaks on its own; empty when it is valid.
    pub(super) fn errors(&self) -> Vec<String> {
        let mut errors = Vec::new();
        if self.tables.is_empty() {
            errors.push("sql has no tables".to_owned());
        }
        for (i, table) in self.tables.iter().enumerate() {
            let name = &table.name;
            if !is_name(name) {
                errors.push(format!(
                    "table `{name}` is not a plain name (lowercase letters, digits and `_`)"
                ));
            }
            if self.tables[..i].iter().any(|t| t.name == *name) {
                errors.push(format!("table `{name}` appears twice"));
            }
            if table.columns.is_empty() {
                errors.push(format!("table `{name}` has no columns"));
            }
            for (j, column) in table.columns.iter().enumerate() {
                if !is_name(&column.name) {
                    errors.push(format!(
                        "column `{}` of `{name}` is not a plain name (lowercase letters, digits \
                         and `_`)",
                        column.name
                    ));
                }
                if table.columns[..j].iter().any(|c| c.name == column.name) {
                    errors.push(format!(
                        "column `{}` of `{name}` appears twice",
                        column.name
                    ));
                }
            }
            for (j, key) in table.key.iter().enumerate() {
                if !table.columns.iter().any(|c| c.name == *key) {
                    errors.push(format!("key `{key}` of `{name}` is not one of its columns"));
                }
                if table.key[..j].contains(key) {
                    errors.push(format!("key `{key}` of `{name}` appears twice"));
                }
            }
        }
        errors
    }

    /// The tables as the harness reads them, `tables.json`.
    pub(crate) fn tables_json(&self) -> Json {
        let table = |table: &SqlTable| {
            let columns: Vec<Json> = table
                .columns
                .iter()
                .map(|c| json!([c.name, c.ty.to_string()]))
                .collect();
            json!({ "name": table.name, "columns": columns, "key": table.key })
        };
        Json::Array(self.tables.iter().map(table).collect())
    }

    /// A case's rows, and its answer when there is one, in canonical form; or everything wrong
    /// with them, each naming its table and row.
    pub(super) fn canonical_case(
        &self,
        args: &[Json],
        expected: Option<&Json>,
    ) -> Result<(Vec<Json>, Option<Json>), Vec<String>> {
        if args.len() != self.tables.len() {
            let names: Vec<&str> = self.tables.iter().map(|t| t.name.as_str()).collect();
            return Err(vec![format!(
                "has the rows of {} table{} but the problem has {} ({})",
                args.len(),
                if args.len() == 1 { "" } else { "s" },
                names.len(),
                names.join(", ")
            )]);
        }
        let mut errors = Vec::new();
        let mut rows = Vec::new();
        for (table, json) in self.tables.iter().zip(args) {
            match table.canonical(json) {
                Ok(json) => rows.push(json),
                Err(why) => errors.push(format!("table `{}`: {why}", table.name)),
            }
        }
        let expected = expected.and_then(|json| match canonical_answer(json) {
            Ok(json) => Some(json),
            Err(why) => {
                errors.push(format!("expected: {why}"));
                None
            }
        });
        if errors.is_empty() {
            Ok((rows, expected))
        } else {
            Err(errors)
        }
    }
}

impl SqlTable {
    fn canonical(&self, json: &Json) -> Result<Json, String> {
        let rows = json
            .as_array()
            .ok_or_else(|| format!("expected a list of rows, got {}", short(json)))?;
        let mut keys = BTreeSet::new();
        let mut canonical = Vec::with_capacity(rows.len());
        for (i, row) in rows.iter().enumerate() {
            let at = i + 1;
            let values = row
                .as_array()
                .ok_or_else(|| format!("row {at}: expected a list, got {}", short(row)))?;
            if values.len() != self.columns.len() {
                return Err(format!(
                    "row {at} has {} values but the table has {} columns",
                    values.len(),
                    self.columns.len()
                ));
            }
            let mut out = Vec::with_capacity(values.len());
            for (column, value) in self.columns.iter().zip(values) {
                let value = match value {
                    Json::Null if self.key.contains(&column.name) => {
                        Err("a key is not NULL".into())
                    }
                    Json::Null => Ok(Json::Null),
                    value => column.ty.canonical(value),
                };
                out.push(value.map_err(|why| format!("row {at}, `{}`: {why}", column.name))?);
            }
            if !self.key.is_empty() {
                let key: Vec<&Json> = self
                    .columns
                    .iter()
                    .zip(&out)
                    .filter(|(column, _)| self.key.contains(&column.name))
                    .map(|(_, value)| value)
                    .collect();
                if !keys.insert(json!(key).to_string()) {
                    return Err(format!(
                        "row {at} has the same key ({}) as another",
                        self.key.join(", ")
                    ));
                }
            }
            canonical.push(Json::Array(out));
        }
        Ok(Json::Array(canonical))
    }
}

/// `{"columns": […], "rows": [[…], …]}`, checked.
fn canonical_answer(json: &Json) -> Result<Json, String> {
    let shape = || "expected {\"columns\": [names], \"rows\": [[values]]}".to_owned();
    let object = json
        .as_object()
        .filter(|o| o.len() == 2)
        .ok_or_else(shape)?;
    let columns = object
        .get("columns")
        .and_then(Json::as_array)
        .ok_or_else(shape)?;
    let rows = object
        .get("rows")
        .and_then(Json::as_array)
        .ok_or_else(shape)?;
    if columns.is_empty() {
        return Err("has no columns".to_owned());
    }
    for (i, column) in columns.iter().enumerate() {
        if !column.is_string() {
            return Err(format!("a column's name is text, not {}", short(column)));
        }
        // Columns are compared by name.
        if columns[..i].contains(column) {
            return Err(format!("column {column} appears twice"));
        }
    }
    for (i, row) in rows.iter().enumerate() {
        let at = i + 1;
        let values = row
            .as_array()
            .ok_or_else(|| format!("row {at}: expected a list, got {}", short(row)))?;
        if values.len() != columns.len() {
            return Err(format!(
                "row {at} has {} values for {} columns",
                values.len(),
                columns.len()
            ));
        }
        if let Some(value) = values.iter().find(|v| v.is_array() || is_plain_object(v)) {
            return Err(format!("row {at}: {} is not a value", short(value)));
        }
    }
    Ok(json.clone())
}

/// An object other than a float JSON has no number for, `{"float": "NaN"}`.
fn is_plain_object(json: &Json) -> bool {
    json.is_object() && json.get("float").and_then(Json::as_str).is_none()
}

#[cfg(test)]
mod tests {
    use super::*;

    fn sql(text: &str) -> Sql {
        toml::from_str(text).unwrap()
    }

    fn staff() -> Sql {
        sql(r#"
            [[tables]]
            name = "staff"
            key = ["id"]
            columns = [
                { name = "id", type = "integer" },
                { name = "name", type = "text" },
                { name = "pay", type = "numeric(10,2)" },
                { name = "since", type = "date" },
            ]
        "#)
    }

    #[test]
    fn types_round_trip() {
        for (name, ty) in PLAIN {
            assert_eq!(SqlType::try_from(name.to_owned()), Ok(ty));
            assert_eq!(ty.to_string(), name);
        }
        let sized = SqlType::try_from("numeric(10, 2)".to_owned()).unwrap();
        assert_eq!(sized.to_string(), "numeric(10,2)");
        for wrong in ["money", "numeric()", "numeric(2,3)", "text; drop table x"] {
            assert!(SqlType::try_from(wrong.to_owned()).is_err(), "{wrong}");
        }
    }

    #[test]
    fn a_case_is_checked_and_made_canonical() {
        let args = [json!([
            [1, "Ana", 12.5, "2026-03-01"],
            [2, null, "7", null]
        ])];
        let answer = json!({"columns": ["n"], "rows": [[2]]});
        let (args, expected) = staff().canonical_case(&args, Some(&answer)).unwrap();
        assert_eq!(
            args,
            [json!([
                [1, "Ana", "12.5", "2026-03-01"],
                [2, null, "7", null]
            ])]
        );
        assert_eq!(expected, Some(answer));
    }

    #[test]
    fn what_is_wrong_with_a_case_names_its_place() {
        let wrong = [
            (
                json!([[1, "Ana", "1"]]),
                "row 1 has 3 values but the table has 4 columns",
            ),
            (
                json!([[1.5, "Ana", "1", null]]),
                "row 1, `id`: expected integer, got 1.5",
            ),
            (
                json!([[null, "Ana", "1", null]]),
                "row 1, `id`: a key is not NULL",
            ),
            (
                json!([[1, null, "x", null]]),
                "row 1, `pay`: expected numeric(10,2), got \"x\"",
            ),
            (
                json!([[1, null, null, null], [1, null, null, null]]),
                "row 2 has the same key (id) as another",
            ),
            (
                json!([[1, null, null, "March"]]),
                "row 1, `since`: expected a date such as \"2026-03-01\", got \"March\"",
            ),
        ];
        for (rows, why) in wrong {
            let found = staff().canonical_case(&[rows], None).unwrap_err();
            assert_eq!(found, [format!("table `staff`: {why}")]);
        }
        let two = json!({"columns": ["a", "a"], "rows": []});
        assert_eq!(
            staff()
                .canonical_case(&[json!([])], Some(&two))
                .unwrap_err(),
            ["expected: column \"a\" appears twice"]
        );
    }

    #[test]
    fn tables_are_checked() {
        let wrong = sql(r#"
            [[tables]]
            name = "Staff"
            key = ["nope"]
            columns = [{ name = "id", type = "integer" }, { name = "id", type = "text" }]
        "#);
        let errors = wrong.errors().join("\n");
        for part in [
            "`Staff` is not a plain name",
            "`id` of `Staff` appears twice",
            "key `nope`",
        ] {
            assert!(errors.contains(part), "{errors}");
        }
        assert!(staff().errors().is_empty());
    }
}
