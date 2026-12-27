SELECT id, total - COALESCE(refunded, 0) AS kept
FROM orders;
