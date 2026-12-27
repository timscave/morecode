## From the start of each chain down

A recursive query has two halves. The first one gives the rows to begin with. The second one finds new rows
from those of the last round, again and again, until a round finds nothing.

```sql
WITH RECURSIVE chain AS (
  SELECT id, name, name AS started_by, 0 AS steps
  FROM learners
  WHERE invited_by IS NULL
  UNION ALL
  SELECT l.id, l.name, c.started_by, c.steps + 1
  FROM chain c
  JOIN learners l ON l.invited_by = c.id
)
SELECT name, started_by, steps
FROM chain
ORDER BY id;
```

Every learner is found once: in round `n`, if they are `n` steps from the start. What belongs to the whole
chain, `started_by`, is handed down unchanged. What grows, `steps`, gets one more.

## From each learner up

You can also let everybody walk up on their own. Each round goes to the next inviter, and at the end only
the rows that reached somebody without an invitation are kept.

```sql
WITH RECURSIVE walk AS (
  SELECT id, name, id AS at, invited_by AS next, 0 AS steps
  FROM learners
  UNION ALL
  SELECT w.id, w.name, l.id, l.invited_by, w.steps + 1
  FROM walk w
  JOIN learners l ON l.id = w.next
)
SELECT w.name, top.name AS started_by, w.steps
FROM walk w
JOIN learners top ON top.id = w.at
WHERE w.next IS NULL
ORDER BY w.id;
```

It makes a row for each step of each learner, so more than the first one. It is the way to go when you want
the chain of **one** learner.
