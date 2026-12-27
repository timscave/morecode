+++
title = "Window functions"
topics = ["Window functions"]
overview = "Look around without grouping"
problems = [
  "leaderboard",
  "top-three-wages",
  "gift-card-balance",
  "day-over-day",
  "first-and-last-order",
  "share-of-the-total",
  "practice-quartiles",
  "median-runtime",
  "seven-day-average",
]
+++

`GROUP BY` turns many rows into one. A window function keeps every row, and lets each one look at the rows
around it.

## What does your problem ask?

- A place, a rank, a numbering: [Ranking](wiki:sql-ranking)
- A total so far, or an average of the last few: [Running totals and frames](wiki:sql-running-totals)
- The row before or after: [LAG and LEAD](wiki:sql-lag-and-lead)
- The best three of each group, or the latest one: [Top N per group](wiki:sql-top-n-per-group)

## The example in code

```sql example
SELECT
  title,
  topic,
  minutes,
  round(avg(minutes) OVER (PARTITION BY topic), 1) AS topic_average
FROM problems
ORDER BY id;
```

| title | topic | minutes | topic_average |
|---|---|---|---|
| Two Bowls | arrays | 10 | 10.0 |
| Lost Keys | hashing | 15 | 15.0 |
| Train Yard | graphs | 45 | 37.5 |
| Night Shift | graphs | 30 | 37.5 |
| Paper Maze | graphs | NULL | 37.5 |

Every problem is still there, with the average of its topic beside it. `GROUP BY topic` would leave one row
for each topic.

## What stands in the brackets

`OVER (…)` makes a function a window function, and says which rows it looks at.

- **`PARTITION BY topic`**: only rows with the same topic. Without it, all of them.
- **`ORDER BY …`**: the order in which they are numbered or added up.
- **A frame**, such as `ROWS 6 PRECEDING`: how far to look back and ahead.

## It runs late

Windows are worked out after `WHERE`, `GROUP BY` and `HAVING`, together with `SELECT`. Two things follow.

- They see **groups**, when there are any: `rank() OVER (ORDER BY count(*) DESC)` works.
- You can't use one in `WHERE`. Work it out in one query, and filter in the query around it.

> **More detail.**
>
> - The `ORDER BY` of a window does not sort the result. That takes one of its own, at the end.
> - Every aggregate can be a window function: `sum`, `avg`, `count`, `max`. `DISTINCT` inside one is not
>   possible in PostgreSQL.
> - Write a window once and use it twice with `WINDOW w AS (PARTITION BY …)` after `HAVING`, then `OVER w`.
