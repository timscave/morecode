## Group, then rank

The window functions run after `GROUP BY`, so they see one row for each learner.

```sql
SELECT
  rank() OVER (ORDER BY count(DISTINCT s.problem_id) DESC) AS place,
  l.name,
  count(DISTINCT s.problem_id) AS solved
FROM learners l
JOIN submissions s ON s.learner_id = l.id
WHERE s.status = 'accepted'
GROUP BY l.id
ORDER BY place, l.id;
```

What the three functions make of 5, 5 and 3 solved problems:

| Function | Places |
|---|---|
| `row_number()` | 1, 2, 3 |
| `rank()` | 1, 1, 3 |
| `dense_rank()` | 1, 1, 2 |

The question asks for the second line, as in a race.

## Count who is ahead

A place is one more than the number of learners with more solved problems. That is what `rank` does, and how
it was done before there were window functions.

```sql
WITH counted AS (
  SELECT l.id, l.name, count(DISTINCT s.problem_id) AS solved
  FROM learners l
  JOIN submissions s ON s.learner_id = l.id
  WHERE s.status = 'accepted'
  GROUP BY l.id
)
SELECT
  (SELECT count(*) + 1 FROM counted ahead WHERE ahead.solved > c.solved) AS place,
  c.name,
  c.solved
FROM counted c
ORDER BY place, c.id;
```
