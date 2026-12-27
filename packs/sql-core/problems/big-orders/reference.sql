SELECT id, customer_id, total
FROM orders
WHERE status = 'paid' AND total >= 50;
