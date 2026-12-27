## Count people, not rows

The rows are submissions, and the question is about learners. `count(DISTINCT …)` counts how many
different values there are.

```sql
SELECT
  problem_id,
  count(DISTINCT learner_id) AS tried,
  count(DISTINCT learner_id) FILTER (WHERE status = 'accepted') AS solved
FROM submissions
GROUP BY problem_id;
```

The condition is on one of the counts and not in `WHERE`. There it would also lower `tried`, and drop a
problem that nobody has solved.

## Without FILTER

A count skips NULL, so a `CASE` with no `ELSE` leaves out the learners you don't want.

```sql
SELECT
  problem_id,
  count(DISTINCT learner_id) AS tried,
  count(DISTINCT CASE WHEN status = 'accepted' THEN learner_id END) AS solved
FROM submissions
GROUP BY problem_id;
```
