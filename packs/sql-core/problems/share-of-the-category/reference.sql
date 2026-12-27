WITH product_revenue AS (
  SELECT p.id, p.category, p.name, sum(i.quantity * i.unit_price) AS revenue
  FROM products p
  JOIN order_items i ON i.product_id = p.id
  GROUP BY p.id
),
category_revenue AS (
  SELECT category, sum(revenue) AS revenue
  FROM product_revenue
  GROUP BY category
)
SELECT p.category, p.name, p.revenue, round(100 * p.revenue / c.revenue, 1) AS share
FROM product_revenue p
JOIN category_revenue c ON c.category = p.category;
