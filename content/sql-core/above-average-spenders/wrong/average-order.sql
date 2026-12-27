SELECT c.id, c.name, sum(o.total) AS spent
FROM customers c
JOIN orders o ON o.customer_id = c.id AND o.status = 'paid'
GROUP BY c.id
HAVING sum(o.total) > (SELECT avg(total) FROM orders WHERE status = 'paid' AND customer_id IS NOT NULL)
ORDER BY spent DESC, c.id;
