+++
title = "Dates and text"
topics = ["Dates and text"]
overview = "Turn a value into what you group by"
problems = [
  "monthly-revenue",
  "email-domains",
  "account-ages",
  "signups-by-weekday",
  "days-with-no-sales",
]
+++

A table holds the exact moment and the exact text. A question asks for the month, the weekday, or the part after the
`@`. A function turns the one into the other.

## What does your problem ask?

- Something for each day, week or month: [Dates and buckets](wiki:sql-dates-and-buckets)
- A row for days on which nothing happened: [Dates and buckets](wiki:sql-dates-and-buckets)
- How long ago, or how much later: [Dates and buckets](wiki:sql-dates-and-buckets)
- A piece of a text, or texts written in different ways: [Text](wiki:sql-text)

## The example in code

```sql example
SELECT
  ordered_at,
  ordered_at::date AS day,
  to_char(ordered_at, 'YYYY-MM') AS month,
  extract(hour FROM ordered_at) AS hour
FROM orders
WHERE status = 'paid'
ORDER BY ordered_at;
```

| ordered_at | day | month | hour |
|---|---|---|---|
| 2026-03-02 08:15:00 | 2026-03-02 | 2026-03 | 8 |
| 2026-03-02 10:00:00 | 2026-03-02 | 2026-03 | 10 |
| 2026-03-03 08:05:00 | 2026-03-03 | 2026-03 | 8 |
| 2026-03-06 08:20:00 | 2026-03-06 | 2026-03 | 8 |

One moment gives a day, a month and an hour. Each of them is a value you can group by.

## Clean first, then group

`GROUP BY` puts equal values together, and nothing else. `Lisbon` and `lisbon` are two groups, and so are 8:15 and 8:16.
Apply the function first, and group by its result.

> **More detail.**
>
> - A condition on `lower(email)` can't use an ordinary index on `email`. An index on the expression
>   itself, `CREATE INDEX ON learners (lower(email))`, helps. More in [Database Indexing](wiki:database-indexing).
> - Functions for dates and text differ between databases more than anything else in SQL. The ideas are the same, and the
>   names are not: what is `date_trunc` here is `DATE_FORMAT` in MySQL.
