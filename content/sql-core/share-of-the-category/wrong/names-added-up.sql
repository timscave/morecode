WITH r AS (
  SELECT p.category, p.name, sum(i.quantity * i.unit_price) AS revenue
  FROM products p JOIN order_items i ON i.product_id = p.id
  GROUP BY p.category, p.name
)
SELECT category, name, revenue, round(100 * revenue / sum(revenue) OVER (PARTITION BY category), 1) AS share
FROM r;
