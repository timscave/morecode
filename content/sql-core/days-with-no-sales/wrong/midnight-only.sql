SELECT d::date AS day
FROM generate_series(
  (SELECT min(ordered_at)::date FROM orders WHERE status = 'paid'),
  (SELECT max(ordered_at)::date FROM orders WHERE status = 'paid'), INTERVAL '1 day'
) d
LEFT JOIN orders o ON o.ordered_at = d AND o.status = 'paid'
WHERE o.id IS NULL
ORDER BY day;
