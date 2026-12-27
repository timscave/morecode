## Left join on the exact day

```sql
SELECT
  l.joined_on,
  count(DISTINCT l.id) AS learners,
  count(DISTINCT s.learner_id) AS returned,
  round(100.0 * count(DISTINCT s.learner_id) / count(DISTINCT l.id), 1) AS retention
FROM learners l
LEFT JOIN submissions s ON s.learner_id = l.id AND s.submitted_at::date = l.joined_on + 7
GROUP BY l.joined_on
ORDER BY l.joined_on;
```

- **The day is in the `ON`.** In `WHERE` it would drop everybody who did not come back, and the retention would be 100
  for each group.
- **`DISTINCT` twice.** Several submissions on that day repeat a learner, in both counts.
- `s.submitted_at = l.joined_on + 7` would only find midnight. Turn the timestamp into its day first.

## One yes or no for each learner

Decide for each learner first, and nothing can be counted twice.

```sql
WITH people AS (
  SELECT
    joined_on,
    EXISTS (
      SELECT 1
      FROM submissions s
      WHERE s.learner_id = l.id AND s.submitted_at::date = l.joined_on + 7
    ) AS came_back
  FROM learners l
)
SELECT
  joined_on,
  count(*) AS learners,
  count(*) FILTER (WHERE came_back) AS returned,
  round(100.0 * count(*) FILTER (WHERE came_back) / count(*), 1) AS retention
FROM people
GROUP BY joined_on
ORDER BY joined_on;
```
