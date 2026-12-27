SELECT problem_id, 100 * count(*) FILTER (WHERE status = 'accepted') / count(*) AS rate
FROM submissions
WHERE status IS NOT NULL
GROUP BY problem_id
ORDER BY rate, problem_id;
