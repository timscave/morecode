WITH sales AS (
  SELECT DISTINCT ordered_at::date AS day
  FROM orders
  WHERE status = 'paid'
)
SELECT d::date AS day
FROM generate_series(
  (SELECT min(day) FROM sales),
  (SELECT max(day) FROM sales),
  INTERVAL '1 day'
) d
WHERE NOT EXISTS (SELECT 1 FROM sales WHERE sales.day = d::date)
ORDER BY day;
