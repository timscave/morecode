SELECT problem_id, round(avg(CASE WHEN status = 'accepted' THEN 1.0 ELSE 0 END), 1) AS rate
FROM submissions
WHERE status IS NOT NULL
GROUP BY problem_id
ORDER BY rate, problem_id;
