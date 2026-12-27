WITH sold AS (
  SELECT p.id, p.name, sum(i.quantity * i.unit_price) AS revenue
  FROM products p JOIN order_items i ON i.product_id = p.id GROUP BY p.id
),
shares AS (SELECT *, round(100 * revenue / sum(revenue) OVER (), 1) AS share FROM sold)
SELECT name, revenue, share, sum(share) OVER (ORDER BY revenue DESC, id) AS running_share
FROM shares ORDER BY revenue DESC, id;
