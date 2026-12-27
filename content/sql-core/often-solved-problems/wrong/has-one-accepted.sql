SELECT problem_id, count(*) AS solves
FROM submissions
GROUP BY problem_id
HAVING count(*) >= 3 AND bool_or(status = 'accepted');
