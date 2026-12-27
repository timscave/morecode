+++
title = "Dates and buckets"
topics = ["Dates and text"]
order = 1
problems = ["monthly-revenue", "account-ages", "signups-by-weekday", "days-with-no-sales"]
+++

A **bucket** is a stretch of time that you count as one: a day, a week, a month. To group by it, cut each moment down to
the start of its bucket.

![Five order times are cut down to the start of their day, and equal days become one group](visuals/sql-day-buckets.json)

## Cut down with DATE_TRUNC

```sql example
SELECT date_trunc('day', ordered_at)::date AS day, count(*) AS orders
FROM orders
GROUP BY date_trunc('day', ordered_at)
ORDER BY day;
```

| day | orders |
|---|---|
| 2026-03-02 | 2 |
| 2026-03-03 | 2 |
| 2026-03-05 | 1 |
| 2026-03-06 | 1 |

`'hour'`, `'week'`, `'month'` and `'year'` work the same way. A week starts on Monday. For days, `ordered_at::date` is
shorter.

**Trunc or extract?** `date_trunc('month', …)` keeps the year: March 2025 and March 2026 are two months.
`extract(month FROM …)` is 3 for both. Use it for questions such as "in which month of the year".

## From, and up to but not including

A stretch of time is safest with its start included and its end not:

```sql example
SELECT id, ordered_at
FROM orders
WHERE ordered_at >= '2026-03-02' AND ordered_at < '2026-03-03'
ORDER BY id;
```

| id | ordered_at |
|---|---|
| 1 | 2026-03-02 08:15:00 |
| 2 | 2026-03-02 10:00:00 |

`BETWEEN '2026-03-02' AND '2026-03-03'` would also take an order at midnight of the 3rd. A date without a time means its
first moment, so `<= '2026-03-02'` leaves out almost all of that day.

## Days on which nothing happened

There was no order on 4 March, so no row says so, and `GROUP BY` can't show it. Make all the days, and left join
the orders.

![A list of all days is joined with the orders, and the day without one stays with a count of 0](visuals/sql-calendar.json)

```sql example
SELECT d::date AS day, count(o.id) AS orders
FROM generate_series(DATE '2026-03-02', DATE '2026-03-06', INTERVAL '1 day') d
LEFT JOIN orders o ON o.ordered_at::date = d::date
GROUP BY d
ORDER BY day;
```

| day | orders |
|---|---|
| 2026-03-02 | 2 |
| 2026-03-03 | 2 |
| 2026-03-04 | 0 |
| 2026-03-05 | 1 |
| 2026-03-06 | 1 |

`count(o.id)`, and not `count(*)`: the row of an empty day is there, with NULL in it.

## How much later

```sql example
SELECT
  DATE '2026-03-09' - DATE '2026-02-02' AS days,
  DATE '2026-02-02' + 7 AS a_week_later,
  age(DATE '2026-03-09', DATE '2026-02-02') AS in_words,
  TIMESTAMP '2026-03-02 10:20' - TIMESTAMP '2026-03-02 10:05' AS between_times;
```

| days | a_week_later | in_words | between_times |
|---|---|---|---|
| 35 | 2026-02-09 | 1 mon 7 days | 00:15:00 |

- Two **dates** give a number of days. Two **timestamps** give an interval.
- `age` counts in months and days, as people do. Months have different lengths, so days divided by 30 is only close.
- For a number of minutes, take `extract(epoch FROM later - earlier) / 60`. The epoch is in seconds.

> **More detail.**
>
> - `extract(isodow FROM day)` is 1 for Monday to 7 for Sunday. `dow` is 0 for Sunday to 6 for Saturday.
> - A real app stores moments as `timestamptz`, which knows the time zone. Then `created_at AT TIME ZONE 'Europe/Lisbon'`
>   comes before the cut, or an order late in the evening lands on the wrong day. The tables here have no zones.
> - A function around the column, as in `ordered_at::date = '2026-03-02'`, can't use an ordinary index on it. The two
>   comparisons above can.

## Common mistakes

- **Comparing a timestamp with a date.** `ordered_at = '2026-03-02'` only finds midnight.
- **The condition on the left-joined table in `WHERE`.** It drops the empty days again. Put it in the `ON`.
- **`extract(month …)` over several years** adds all the Marches together.
- **`CURRENT_DATE` in a report**: it gives another answer tomorrow. Write the date the question names.
