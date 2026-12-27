SELECT id, name, email
FROM customers
WHERE id NOT IN (SELECT customer_id FROM orders);
