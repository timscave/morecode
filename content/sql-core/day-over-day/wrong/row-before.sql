WITH daily AS (SELECT submitted_at::date AS day, count(*) AS submissions FROM submissions GROUP BY 1)
SELECT day, submissions, submissions - lag(submissions) OVER (ORDER BY day) AS change
FROM daily ORDER BY day;
