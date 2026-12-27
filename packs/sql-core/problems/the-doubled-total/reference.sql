SELECT
  o.id AS order_id,
  COALESCE(i.billed, 0) AS billed,
  COALESCE(p.paid, 0) AS paid
FROM orders o
LEFT JOIN (
  SELECT order_id, sum(quantity * unit_price) AS billed
  FROM order_items
  GROUP BY order_id
) i ON i.order_id = o.id
LEFT JOIN (
  SELECT order_id, sum(amount) AS paid
  FROM payments
  GROUP BY order_id
) p ON p.order_id = o.id
WHERE o.status <> 'cancelled'
ORDER BY o.id;
