SELECT
  problem_id,
  COALESCE(round(100.0 * count(*) FILTER (WHERE status = 'accepted') / NULLIF(count(status), 0), 1), 0) AS rate
FROM submissions
GROUP BY problem_id
ORDER BY rate, problem_id;
