SELECT problem_id, percentile_cont(0.5) WITHIN GROUP (ORDER BY runtime_ms) AS median_ms
FROM submissions WHERE status = 'accepted'
GROUP BY problem_id;
