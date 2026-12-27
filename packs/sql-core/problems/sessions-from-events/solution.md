## Mark the starts, add up the marks

1. `lag` finds the event before.
2. An event with nothing before it, or with a pause of more than 30 minutes, gets a 1. All the others get a 0.
3. The running total of the marks goes up by one at each start, and stays the same within a session.

```sql
WITH marked AS (
  SELECT
    id,
    learner_id,
    happened_at,
    CASE
      WHEN happened_at - lag(happened_at) OVER (PARTITION BY learner_id ORDER BY happened_at, id)
        <= INTERVAL '30 minutes'
      THEN 0
      ELSE 1
    END AS starts
  FROM events
),
numbered AS (
  SELECT
    learner_id,
    happened_at,
    sum(starts) OVER (PARTITION BY learner_id ORDER BY happened_at, id) AS session
  FROM marked
)
SELECT
  learner_id,
  session,
  min(happened_at) AS started_at,
  max(happened_at) AS ended_at,
  count(*) AS events
FROM numbered
GROUP BY learner_id, session
ORDER BY learner_id, session;
```

- **The test asks what goes on, not what is new.** For the first event `lag` is NULL, so the comparison is unknown, and
  `ELSE 1` marks it as a start with no extra line.
- **Pauses are between neighbours.** A session can last for hours, as long as something happens every half hour. Comparing
  with the start of the session is another question, and `lag` can't answer it.
- The day minus number trick of a [streak](wiki:sql-gaps-and-islands) does not work here, as the steps have no fixed size.
