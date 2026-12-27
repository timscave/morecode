+++
title = "Counting the right thing"
topics = ["Aggregation"]
order = 2
problems = ["solvers-per-problem", "average-basket", "solved-them-all"]
+++

`count(*)`, `count(column)` and `count(DISTINCT column)` count three different things. Before you write
one, say what a single unit of your answer is.

![The same five rows counted three ways: 5 rows, 4 values that are not NULL, 2 different values](visuals/sql-three-counts.json)

## Three counts

| | Counts |
|---|---|
| `count(*)` | rows |
| `count(status)` | rows where `status` is not NULL |
| `count(DISTINCT learner_id)` | different values, without NULL |

## The example in code

```sql example
SELECT
  problem_id,
  count(*) AS submissions,
  count(status) AS judged,
  count(DISTINCT learner_id) AS learners
FROM submissions
GROUP BY problem_id
ORDER BY problem_id;
```

| problem_id | submissions | judged | learners |
|---|---|---|---|
| 1 | 4 | 4 | 3 |
| 2 | 2 | 2 | 1 |
| 3 | 1 | 1 | 1 |
| 4 | 3 | 2 | 3 |
