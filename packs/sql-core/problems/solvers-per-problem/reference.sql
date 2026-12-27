SELECT
  problem_id,
  count(DISTINCT learner_id) AS tried,
  count(DISTINCT learner_id) FILTER (WHERE status = 'accepted') AS solved
FROM submissions
GROUP BY problem_id;
