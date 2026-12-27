SELECT c.id AS customer_id, c.name, o.id AS order_id, o.total
FROM customers c
JOIN orders o ON o.customer_id = c.id
WHERE NOT EXISTS (
  SELECT 1
  FROM orders later
  WHERE later.customer_id = o.customer_id
    AND (later.ordered_at, later.id) > (o.ordered_at, o.id)
);
