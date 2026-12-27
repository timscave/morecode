SELECT
  id,
  CASE WHEN status = 'cancelled' THEN 0 ELSE total - COALESCE(refunded, 0) END AS kept
FROM orders;
