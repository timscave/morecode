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
