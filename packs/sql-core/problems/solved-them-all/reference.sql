SELECT learner_id
FROM submissions
WHERE status = 'accepted'
GROUP BY learner_id
HAVING count(DISTINCT problem_id) = (SELECT count(*) FROM problems);
