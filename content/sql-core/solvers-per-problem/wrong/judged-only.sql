SELECT
  problem_id,
  count(DISTINCT learner_id) AS tried,
  count(DISTINCT learner_id) FILTER (WHERE status = 'accepted') AS solved
FROM submissions
WHERE status IS NOT NULL
GROUP BY problem_id;
