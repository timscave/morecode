SELECT problem_id, count(DISTINCT learner_id) AS tried, count(DISTINCT learner_id) AS solved
FROM submissions
WHERE status = 'accepted'
GROUP BY problem_id;
