SELECT o.id AS order_id, COALESCE(sum(i.quantity * i.unit_price), 0) AS billed, COALESCE(max(p.paid), 0) AS paid
FROM orders o
LEFT JOIN order_items i ON i.order_id = o.id
LEFT JOIN (SELECT order_id, amount AS paid FROM payments) p ON p.order_id = o.id
WHERE o.status <> 'cancelled'
GROUP BY o.id
ORDER BY o.id;
