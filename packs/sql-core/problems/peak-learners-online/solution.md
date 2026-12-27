## Changes, and their running total

Each session is +1 when it starts and −1 when it ends. All that happens at one moment is added up first, so that somebody who
leaves and somebody who comes at 10:00 cancel out.

```sql
WITH changes AS (
  SELECT started_at AS moment, 1 AS change
  FROM study_sessions
  UNION ALL
  SELECT ended_at, -1
  FROM study_sessions
  WHERE ended_at IS NOT NULL
),
moments AS (
  SELECT moment, sum(change) AS change
  FROM changes
  GROUP BY moment
),
online AS (
  SELECT moment, sum(change) OVER (ORDER BY moment) AS learners
  FROM moments
)
SELECT learners AS peak, moment AS reached_at
FROM online
ORDER BY learners DESC, moment
LIMIT 1;
```

- **`UNION ALL`**, because two sessions that start together are two changes. `UNION` would make them one.
- **A session with no end** has only its +1.
- It sorts once, and then goes over the changes once. This is called a **sweep line**.

## Look at every start

The peak is always at a start, so count for each one who is online then.

```sql
SELECT count(*) AS peak, s.started_at AS reached_at
FROM (SELECT DISTINCT started_at FROM study_sessions) s
JOIN study_sessions o
  ON o.started_at <= s.started_at
  AND (o.ended_at > s.started_at OR o.ended_at IS NULL)
GROUP BY s.started_at
ORDER BY peak DESC, reached_at
LIMIT 1;
```

It is shorter, and compares every start with every session. For 100,000 sessions that is far too much work.
