SELECT learner_id, count(*) AS attempts, max(submitted_at) AS last_at
FROM submissions
GROUP BY learner_id
ORDER BY attempts DESC, last_at DESC;
