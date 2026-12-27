SELECT p.id, p.name
FROM products p
WHERE NOT EXISTS (
  SELECT 1
  FROM order_items i
  JOIN orders o ON o.id = i.order_id
  WHERE i.product_id = p.id
    AND o.status = 'paid'
    AND o.ordered_at >= '2026-03-01'
    AND o.ordered_at < '2026-04-01'
);
