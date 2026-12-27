SELECT a.name AS product, b.name AS ingredient, p.quantity
FROM product_parts p
JOIN products a ON a.id = p.product_id
JOIN products b ON b.id = p.part_id
WHERE NOT EXISTS (SELECT 1 FROM product_parts q WHERE q.product_id = p.part_id);
