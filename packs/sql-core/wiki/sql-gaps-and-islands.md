+++
title = "Gaps and islands"
topics = ["Interview patterns"]
order = 1
problems = ["missing-receipt-numbers", "longest-streak"]
+++

An **island** is a run of values that follow each other, such as four days in a row. A **gap** is what is missing between two
islands.

![Days are numbered; the day minus its number stays the same within a streak and changes after a gap](visuals/sql-day-minus-number.json)

## Islands: value minus number

Number the rows in order. Inside an island, the value and the number both grow by 1, so their difference stays the same. After a gap it
is another one. That gives each island something to group by.

```sql example
WITH days AS (
  SELECT DISTINCT submitted_at::date AS day
  FROM submissions
  WHERE learner_id = 1 AND status = 'accepted'
),
numbered AS (
  SELECT day, day - row_number() OVER (ORDER BY day)::integer AS island
  FROM days
)
SELECT min(day) AS first_day, max(day) AS last_day, count(*) AS days
FROM numbered
GROUP BY island
ORDER BY first_day;
```

| first_day | last_day | days |
|---|---|---|
| 2026-03-02 | 2026-03-04 | 3 |
| 2026-03-07 | 2026-03-07 | 1 |

- The value in `island` has no meaning. It only has to be equal within one run.
- **Each value once.** A day that is there twice moves the number on, but not the day. Hence the `DISTINCT`.
- For several learners, number with `PARTITION BY learner_id` and group by `learner_id, island`.

## Gaps: look at the next one

For what is missing, no numbers are needed. Where the next value is further than 1 away, there is a gap between them.

```sql example
SELECT id, next_id, next_id - id - 1 AS missing
FROM (
  SELECT id, lead(id) OVER (ORDER BY id) AS next_id
  FROM orders
) pairs
WHERE next_id > id + 1
ORDER BY id;
```

| id | next_id | missing |
|---|---|---|
| 3 | 5 | 1 |
| 6 | 9 | 2 |

The missing numbers begin at `id + 1` and end at `next_id - 1`.

> **More detail.**
>
> - The trick needs steps of the same size: 1 day, 1 number, or 1 hour after a `date_trunc`. For "no pause longer than 30 minutes",
>   mark the starts and add them up, as for [sessions](wiki:sql-sessions-and-funnels).
> - Months have different lengths. Turn them into a number first: `year * 12 + month`.
> - For rows with the same value in a row, such as "five wrong answers one after the other", subtract two numberings: one over all rows
>   and one `PARTITION BY status`. Then group by the status **and** the difference.

## Common mistakes

- **Counting all days** gives how many there are, not how many in a row.
- **`row_number` is a `bigint`.** A date minus a `bigint` is an error in PostgreSQL, so write `::integer` after the window.
- **Grouping by the island alone.** Two learners can have the same value in it. Group by the learner as well.
