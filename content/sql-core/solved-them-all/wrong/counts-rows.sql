SELECT learner_id
FROM submissions
WHERE status = 'accepted'
GROUP BY learner_id
HAVING count(*) >= (SELECT count(*) FROM problems);
