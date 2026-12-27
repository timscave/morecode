WITH r AS (
  SELECT p.id, p.category, p.name, sum(i.quantity * i.unit_price) AS revenue, sum(i.quantity) AS pieces
  FROM products p JOIN order_items i ON i.product_id = p.id
  GROUP BY p.id
)
SELECT category, name, revenue, round(100.0 * pieces / sum(pieces) OVER (PARTITION BY category), 1) AS share
FROM r;
