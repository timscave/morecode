WITH daily AS (SELECT submitted_at::date AS day, count(*) AS submissions FROM submissions GROUP BY 1)
SELECT a.day, a.submissions, a.submissions - COALESCE(b.submissions, 0) AS change
FROM daily a LEFT JOIN daily b ON b.day = a.day - 1 ORDER BY a.day;
