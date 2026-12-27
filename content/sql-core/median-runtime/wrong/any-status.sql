SELECT problem_id, percentile_cont(0.5) WITHIN GROUP (ORDER BY runtime_ms) AS median_ms
FROM submissions WHERE runtime_ms IS NOT NULL
GROUP BY problem_id;
