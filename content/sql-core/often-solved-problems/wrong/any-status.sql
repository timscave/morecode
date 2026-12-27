SELECT problem_id, count(*) AS solves
FROM submissions
GROUP BY problem_id
HAVING count(*) >= 3;
