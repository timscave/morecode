SELECT problem_id, count(*) AS tried, count(*) FILTER (WHERE status = 'accepted') AS solved
FROM submissions
GROUP BY problem_id;
