WITH RECURSIVE content AS (
  SELECT product_id, part_id, quantity
  FROM product_parts
  UNION ALL
  SELECT c.product_id, p.part_id, c.quantity * p.quantity
  FROM content c
  JOIN product_parts p ON p.product_id = c.part_id
)
SELECT product.name AS product, ingredient.name AS ingredient, sum(c.quantity) AS quantity
FROM content c
JOIN products product ON product.id = c.product_id
JOIN products ingredient ON ingredient.id = c.part_id
WHERE NOT EXISTS (SELECT 1 FROM product_parts p WHERE p.product_id = c.part_id)
GROUP BY product.id, ingredient.id;
