SELECT c.id AS customer_id, c.name, max(o.id) AS order_id, max(o.total) AS total
FROM customers c
JOIN orders o ON o.customer_id = c.id
GROUP BY c.id;
