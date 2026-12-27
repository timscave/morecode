## Walk down and multiply

```sql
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
```

- **The first half** is every product with its direct parts. **The second half** opens each part found in
  the last round, and keeps the product it all started from.
- **Multiply on the way down, add up at the end.** The quantities along one way belong together. Two
  different ways to the same ingredient are added.
- **`UNION ALL`, not `UNION`.** `UNION` drops equal rows. If two different parts each lead to 2 croissants,
  the two rows look the same and one of them is lost.

This is known as a **bill of materials**, and it is the same walk as for folders, teams or comments with
replies.
