SELECT learner_id, count(DISTINCT submitted_at::date) AS longest_streak
FROM submissions WHERE status = 'accepted' GROUP BY learner_id;
