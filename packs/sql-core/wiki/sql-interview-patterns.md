+++
title = "Interview patterns"
topics = ["Interview patterns"]
overview = "The questions that come back"
problems = [
  "missing-receipt-numbers",
  "duplicate-customers",
  "overlapping-bookings",
  "longest-streak",
  "day-seven-retention",
  "sessions-from-events",
  "signup-funnel",
  "peak-learners-online",
]
+++

A few questions come back in many interviews, each time with another story. Learn to recognise them. Each one is put together
from what you already know.

## What does your problem ask?

- Days in a row, or numbers that are missing: [Gaps and islands](wiki:sql-gaps-and-islands)
- Visits, made out of single events: [Sessions and funnels](wiki:sql-sessions-and-funnels)
- How many get from one step to the next: [Sessions and funnels](wiki:sql-sessions-and-funnels)
- Two things at the same time, or the most at once: [Sessions and funnels](wiki:sql-sessions-and-funnels)
- Who comes back after a week: [Retention](wiki:sql-retention)
- The same person twice, or only the newest row: [Duplicates and latest rows](wiki:sql-duplicates-and-latest-rows)

## How to begin

1. **Say what one row of the answer is.** One learner? One day? One session? This decides the last `GROUP BY`.
2. **Say what one row of each table is**, and which rows can repeat. Two solved problems on one day are two rows.
3. **Ask about the edges.** Does the last day count? What about NULL, equal times, or somebody with no row at all?
4. **Build it in steps.** Put each one in a `WITH`, and look at its result before you write the next.

## The example in code

"On how many days did each learner solve something?" One row for each learner, and the days can repeat:

```sql example
WITH solving_days AS (
  SELECT DISTINCT learner_id, submitted_at::date AS day
  FROM submissions
  WHERE status = 'accepted'
)
SELECT l.name, count(d.day) AS days
FROM learners l
LEFT JOIN solving_days d ON d.learner_id = l.id
GROUP BY l.id, l.name
ORDER BY days DESC, l.id;
```

| name | days |
|---|---|
| Nour | 4 |
| Ivo | 1 |
| Mei | 1 |
| Lena | 0 |
| Otis | 0 |
| Ines | 0 |

The first step takes away what repeats. The second starts from the learners, so those with no day stay, with 0.

> **More detail.**
>
> When the query is right, the next question is often "and with a hundred million rows?". Good things to talk about:
> filtering early, an index for the join and the order, and self joins that compare every row with every other. A window
> function sorts once instead. See [Joins at Scale](wiki:joins-at-scale).
