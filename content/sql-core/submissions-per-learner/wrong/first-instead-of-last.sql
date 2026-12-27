SELECT learner_id, count(*) AS attempts, min(submitted_at) AS last_at
FROM submissions
GROUP BY learner_id
ORDER BY attempts DESC, learner_id;
