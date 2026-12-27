+++
title = "LAG and LEAD"
topics = ["Window functions"]
order = 3
problems = ["day-over-day"]
+++

`lag(x)` is the `x` of the row before, and `lead(x)` that of the row after. "Before" is what the `ORDER BY` of the
window says.

![Each day reads the count of the row before it, and the difference is worked out in the row itself](visuals/sql-lag.json)

## Compare with the row before

```sql example
WITH daily AS (
  SELECT submitted_at::date AS day, count(*) AS submissions
  FROM submissions
  GROUP BY submitted_at::date
)
SELECT
  day,
  submissions,
  lag(submissions) OVER (ORDER BY day) AS before,
  submissions - lag(submissions) OVER (ORDER BY day) AS change
FROM daily
ORDER BY day;
```

| day | submissions | before | change |
|---|---|---|---|
| 2026-03-02 | 2 | NULL | NULL |
| 2026-03-03 | 3 | 2 | 1 |
| 2026-03-04 | 1 | 3 | -2 |
| 2026-03-05 | 1 | 1 | 0 |
| 2026-03-06 | 1 | 1 | 0 |
| 2026-03-07 | 2 | 1 | 1 |

The first row has none before it, so `lag` is NULL there, and so is the difference.

## The row before is not the day before

From 5 to 6 March is one day, and from 5 to 7 March is two. `lag` does not know that: it takes the row before,
however long ago it was.

When the question says "the day before", read its date as well and check it:

```sql example
WITH daily AS (
  SELECT DISTINCT submitted_at::date AS day
  FROM submissions
  WHERE learner_id = 1
)
SELECT day, day - lag(day) OVER (ORDER BY day) AS days_since
FROM daily
ORDER BY day;
```

| day | days_since |
|---|---|
| 2026-03-02 | NULL |
| 2026-03-03 | 1 |
| 2026-03-04 | 1 |
| 2026-03-07 | 3 |

A difference of 1 means the day before. That number is also how you find the end of a
[streak](wiki:sql-gaps-and-islands).

## Use it when

- A change, a growth or a gap: from one day, one order or one price to the next.
- How long something took: `lead(happened_at) OVER (…) - happened_at` is the time until the next event.
- A new visit begins after a pause: compare each event with the one before
  ([Sessions](wiki:sql-sessions-and-funnels)).

> **More detail.**
>
> - `lag(x, 7)` goes 7 rows back, and `lag(x, 1, 0)` gives 0 in place of NULL when there is no such row.
> - Growth in percent is `100.0 * (x - before) / NULLIF(before, 0)`. The `NULLIF` is for a day with nothing.

## Common mistakes

- **`PARTITION BY` forgotten.** The first order of one customer is then compared with the last of another.
- **`WHERE` takes away the row before.** Filter for March, and the first of March has nothing to compare with. Look
  back first and filter outside.
- **A tie in the order**: which of the two rows is "before" is left to chance.
