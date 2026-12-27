SELECT
  problem_id,
  round(100.0 * count(*) FILTER (WHERE status = 'accepted') / count(*), 1) AS rate
FROM submissions
GROUP BY problem_id
ORDER BY rate, problem_id;
