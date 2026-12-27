SELECT id, CASE WHEN status = 'cancelled' THEN 0 ELSE total - refunded END AS kept
FROM orders;
