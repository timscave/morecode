SELECT DISTINCT p.id, p.name
FROM products p
LEFT JOIN order_items i ON i.product_id = p.id
LEFT JOIN orders o ON o.id = i.order_id AND o.status = 'paid'
  AND o.ordered_at >= '2026-03-01' AND o.ordered_at < '2026-04-01'
WHERE o.id IS NULL;
