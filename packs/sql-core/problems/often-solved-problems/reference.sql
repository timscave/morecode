SELECT problem_id, count(*) AS solves
FROM submissions
WHERE status = 'accepted'
GROUP BY problem_id
HAVING count(*) >= 3;
