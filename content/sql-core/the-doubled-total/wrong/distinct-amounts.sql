SELECT
  o.id AS order_id,
  COALESCE(sum(DISTINCT i.quantity * i.unit_price), 0) AS billed,
  COALESCE(sum(DISTINCT p.amount), 0) AS paid
FROM orders o
LEFT JOIN order_items i ON i.order_id = o.id
LEFT JOIN payments p ON p.order_id = o.id
WHERE o.status <> 'cancelled'
GROUP BY o.id
ORDER BY o.id;
