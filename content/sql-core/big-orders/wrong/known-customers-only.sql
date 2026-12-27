SELECT id, customer_id, total
FROM orders
WHERE status = 'paid' AND total >= 50 AND customer_id IS NOT NULL;
