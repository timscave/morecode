SELECT d::date AS day
FROM generate_series(
  (SELECT min(ordered_at)::date FROM orders), (SELECT max(ordered_at)::date FROM orders), INTERVAL '1 day'
) d
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.status = 'paid' AND o.ordered_at::date = d::date)
ORDER BY day;
