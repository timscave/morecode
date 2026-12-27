SELECT o.id, COALESCE(c.name, 'Walk-in') AS customer, o.total
FROM orders o
LEFT JOIN customers c ON c.id = o.customer_id
ORDER BY o.id;
