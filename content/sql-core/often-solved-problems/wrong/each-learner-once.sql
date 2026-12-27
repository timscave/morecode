SELECT problem_id, count(DISTINCT learner_id) AS solves
FROM submissions
WHERE status = 'accepted'
GROUP BY problem_id
HAVING count(DISTINCT learner_id) >= 3;
