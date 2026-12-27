WITH sold AS (
  SELECT p.id, p.name, sum(i.quantity * i.unit_price) AS revenue
  FROM products p JOIN order_items i ON i.product_id = p.id GROUP BY p.id
)
SELECT name, revenue, round(100 * revenue / sum(revenue) OVER (ORDER BY revenue DESC, id), 1) AS share,
  round(100 * sum(revenue) OVER (ORDER BY revenue DESC, id) / sum(revenue) OVER (), 1) AS running_share
FROM sold ORDER BY revenue DESC, id;
