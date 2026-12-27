SELECT c.id AS customer_id, c.name, o.id AS order_id, o.total
FROM customers c
JOIN orders o ON o.customer_id = c.id
WHERE o.id = (SELECT max(id) FROM orders m WHERE m.customer_id = c.id);
