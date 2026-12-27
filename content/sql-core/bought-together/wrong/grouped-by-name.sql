SELECT p.name AS product, q.name AS with_product, count(*) AS orders
FROM order_items a
JOIN order_items b ON b.order_id = a.order_id AND a.product_id < b.product_id
JOIN products p ON p.id = a.product_id
JOIN products q ON q.id = b.product_id
GROUP BY p.name, q.name
HAVING count(*) >= 2
ORDER BY orders DESC, min(p.id), min(q.id);
