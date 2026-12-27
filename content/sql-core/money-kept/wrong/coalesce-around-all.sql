SELECT id, CASE WHEN status = 'cancelled' THEN 0 ELSE COALESCE(total - refunded, 0) END AS kept
FROM orders;
