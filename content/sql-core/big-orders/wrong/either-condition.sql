SELECT id, customer_id, total
FROM orders
WHERE status = 'paid' OR total >= 50;
