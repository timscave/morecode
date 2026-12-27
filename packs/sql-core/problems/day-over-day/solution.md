## LAG, and a look at the day

`lag` reads a value of the row before. If the community rested on Wednesday, the row before Thursday is Tuesday.
So use the number only when the day fits.

```sql
WITH daily AS (
  SELECT submitted_at::date AS day, count(*) AS submissions
  FROM submissions
  GROUP BY submitted_at::date
)
SELECT
  day,
  submissions,
  CASE
    WHEN lag(day) OVER (ORDER BY day) = day - 1
    THEN submissions - lag(submissions) OVER (ORDER BY day)
  END AS change
FROM daily
ORDER BY day;
```

A `CASE` without `ELSE` gives NULL, which covers the first day too: `lag` has no row to read there.

## Join each day with the one before

```sql
WITH daily AS (
  SELECT submitted_at::date AS day, count(*) AS submissions
  FROM submissions
  GROUP BY submitted_at::date
)
SELECT today.day, today.submissions, today.submissions - yesterday.submissions AS change
FROM daily today
LEFT JOIN daily yesterday ON yesterday.day = today.day - 1
ORDER BY today.day;
```

Here the condition says exactly what is meant, and a day that is missing gives NULL by itself.
