+++
title = "Aggregation"
topics = ["Aggregation"]
overview = "Many rows become one"
problems = [
  "submissions-per-learner",
  "often-solved-problems",
  "solvers-per-problem",
  "revenue-by-status",
  "average-basket",
  "solved-them-all",
  "acceptance-rate",
]
+++

An aggregate takes many rows and gives one value: how many, how much, the first, the last. `GROUP BY`
says for whom.

## What does your problem ask?

- Something "for each", or only the groups that pass a test: [GROUP BY and HAVING](wiki:sql-group-by-and-having)
- How many, and of what: rows, values or different values: [Counting the right thing](wiki:sql-counting)
- Several totals next to each other, or a percentage: [Conditional totals](wiki:sql-conditional-totals)

## The example in code

```sql example
SELECT
  count(*) AS orders,
  sum(total) AS money,
  round(avg(total), 2) AS average,
  min(total) AS smallest,
  max(ordered_at) AS latest
FROM orders;
```

| orders | money | average | smallest | latest |
|---|---|---|---|---|
| 6 | 48.20 | 8.03 | 2.20 | 2026-03-06 08:20:00 |
