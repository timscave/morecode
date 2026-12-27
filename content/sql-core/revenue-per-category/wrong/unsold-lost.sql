SELECT p.category, sum(i.quantity * i.unit_price) AS revenue
FROM products p
JOIN order_items i ON i.product_id = p.id
JOIN orders o ON o.id = i.order_id
WHERE o.status = 'paid'
GROUP BY p.category
ORDER BY revenue DESC, p.category;
