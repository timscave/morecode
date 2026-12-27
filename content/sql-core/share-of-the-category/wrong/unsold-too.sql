WITH r AS (
  SELECT p.id, p.category, p.name, COALESCE(sum(i.quantity * i.unit_price), 0) AS revenue
  FROM products p LEFT JOIN order_items i ON i.product_id = p.id
  GROUP BY p.id
)
SELECT category, name, revenue,
  round(100 * revenue / NULLIF(sum(revenue) OVER (PARTITION BY category), 0), 1) AS share
FROM r;
