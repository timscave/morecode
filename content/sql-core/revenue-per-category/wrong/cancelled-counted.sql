SELECT p.category, COALESCE(sum(i.quantity * i.unit_price), 0) AS revenue
FROM products p
LEFT JOIN order_items i ON i.product_id = p.id
LEFT JOIN orders o ON o.id = i.order_id AND o.status = 'paid'
GROUP BY p.category
ORDER BY revenue DESC, p.category;
