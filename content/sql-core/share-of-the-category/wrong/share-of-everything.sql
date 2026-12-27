SELECT p.category, p.name, sum(i.quantity * i.unit_price) AS revenue,
  round(100 * sum(i.quantity * i.unit_price) / (SELECT sum(quantity * unit_price) FROM order_items), 1) AS share
FROM products p
JOIN order_items i ON i.product_id = p.id
GROUP BY p.id;
