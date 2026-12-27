SELECT id, CASE WHEN status = 'paid' THEN total ELSE 0 END AS kept
FROM orders;
