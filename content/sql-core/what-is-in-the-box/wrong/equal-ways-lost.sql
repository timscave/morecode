WITH RECURSIVE content AS (
  SELECT product_id, part_id, quantity FROM product_parts
  UNION
  SELECT c.product_id, p.part_id, c.quantity * p.quantity
  FROM content c JOIN product_parts p ON p.product_id = c.part_id
)
SELECT a.name AS product, b.name AS ingredient, sum(c.quantity) AS quantity
FROM content c JOIN products a ON a.id = c.product_id JOIN products b ON b.id = c.part_id
WHERE NOT EXISTS (SELECT 1 FROM product_parts p WHERE p.product_id = c.part_id)
GROUP BY a.id, b.id;
