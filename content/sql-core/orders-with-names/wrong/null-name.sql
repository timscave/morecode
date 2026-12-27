SELECT o.id, c.name AS customer, o.total
FROM orders o
LEFT JOIN customers c ON c.id = o.customer_id
ORDER BY o.id;
