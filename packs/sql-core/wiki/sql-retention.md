+++
title = "Retention"
topics = ["Interview patterns"]
order = 3
problems = ["day-seven-retention"]
+++

Retention asks who comes back. Of all the people who started at the same time, how many were still active some time later?

![A group of learners with their first day, and which of them came back one, three and seven days later](visuals/sql-cohort.json)

## Three things to settle first

- **The group.** People who started on the same day, or in the same month. Such a group is called a **cohort**.
- **Active.** What counts as coming back: a visit, a submission, a purchase?
- **When.** "Day 7" can mean exactly on the 7th day, at some time up to it, or on it and later. These are three different numbers. If the
  question doesn't say, ask.

## A share of each group

Everybody counts in the group, and some of them count as returned. So start with the group and **left join** what they did.

```sql example
SELECT
  date_trunc('month', l.joined_on)::date AS joined,
  count(DISTINCT l.id) AS learners,
  count(DISTINCT s.learner_id) AS active_in_march,
  round(100.0 * count(DISTINCT s.learner_id) / count(DISTINCT l.id), 1) AS percent
FROM learners l
LEFT JOIN submissions s
  ON s.learner_id = l.id
  AND s.submitted_at >= '2026-03-01'
  AND s.submitted_at < '2026-04-01'
GROUP BY date_trunc('month', l.joined_on)
ORDER BY joined;
```

| joined | learners | active_in_march | percent |
|---|---|---|---|
| 2026-01-01 | 2 | 2 | 100.0 |
| 2026-02-01 | 2 | 1 | 50.0 |
| 2026-03-01 | 2 | 0 | 0.0 |

- The time goes in the `ON`. In `WHERE` it would drop everybody who did not come back.
- `DISTINCT` in both counts: somebody with four submissions has four rows, and is one person.

## Every day at once

For a curve over many days, work out how many days after the start each activity was, and group by that.

```sql example
WITH active AS (
  SELECT DISTINCT learner_id, submitted_at::date AS day
  FROM submissions
),
started AS (
  SELECT learner_id, min(day) AS first_day
  FROM active
  GROUP BY learner_id
)
SELECT a.day - s.first_day AS days_later, count(*) AS learners
FROM active a
JOIN started s ON s.learner_id = a.learner_id
GROUP BY a.day - s.first_day
ORDER BY days_later;
```

| days_later | learners |
|---|---|
| 0 | 3 |
| 1 | 1 |
| 2 | 1 |
| 3 | 2 |
| 5 | 2 |

Here everybody starts with their first submission, so day 0 has all three. A day on which nobody came back is not in the result.
If it has to be there, start from a [list of days](wiki:sql-dates-and-buckets).

> **More detail.**
>
> - **The youngest groups look bad.** Somebody who joined three days ago can't have come back on day 7. Leave out the groups
>   whose day 7 is still to come, or say that their numbers are not final.
> - For one row per cohort and a column for each day, put a condition in each count:
>   `count(*) FILTER (WHERE days_later = 1) AS day_1`. See [Conditional totals](wiki:sql-conditional-totals).
> - The opposite of retention is **churn**: the share that did not come back.

## Common mistakes

- **Dividing by those who came back**, because an inner join lost the others. The result is 100 percent.
- **Whole numbers.** `2 / 3` is 0. Begin with `100.0 *`.
- **A timestamp compared with a date plus 7** only finds midnight. Turn the timestamp into its day first.
