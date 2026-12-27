## Day minus number

In a streak, the day goes up by one in each row, and so does `row_number`. Their difference does not move. After a
gap the day has jumped, and the number has not, so the difference is a new one.

| day | number | day − number |
|---|---|---|
| 2 March | 1 | 1 March |
| 3 March | 2 | 1 March |
| 4 March | 3 | 1 March |
| 7 March | 4 | 3 March |

```sql
WITH days AS (
  SELECT DISTINCT learner_id, submitted_at::date AS day
  FROM submissions
  WHERE status = 'accepted'
),
numbered AS (
  SELECT
    learner_id,
    day - row_number() OVER (PARTITION BY learner_id ORDER BY day)::integer AS streak
  FROM days
),
streaks AS (
  SELECT learner_id, count(*) AS length
  FROM numbered
  GROUP BY learner_id, streak
)
SELECT learner_id, max(length) AS longest_streak
FROM streaks
GROUP BY learner_id;
```

The date in `streak` means nothing by itself. It only has to be the same for the days that belong together.
**`DISTINCT` comes first**: with two rows for one day, the number would run ahead of the day and break the streak.

## Mark where a streak starts

A day starts a streak when the day before is not the row before it. Adding up those marks numbers the streaks. It is
longer, and it also works when the rule is not "one day later", as with
[sessions](wiki:sql-sessions-and-funnels).

```sql
WITH days AS (
  SELECT DISTINCT learner_id, submitted_at::date AS day
  FROM submissions
  WHERE status = 'accepted'
),
marked AS (
  SELECT
    learner_id,
    day,
    CASE WHEN day - lag(day) OVER (PARTITION BY learner_id ORDER BY day) = 1 THEN 0 ELSE 1 END AS starts
  FROM days
),
numbered AS (
  SELECT learner_id, sum(starts) OVER (PARTITION BY learner_id ORDER BY day) AS streak
  FROM marked
)
SELECT learner_id, max(length) AS longest_streak
FROM (
  SELECT learner_id, count(*) AS length
  FROM numbered
  GROUP BY learner_id, streak
) streaks
GROUP BY learner_id;
```
