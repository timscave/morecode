SELECT customer_id, min(total) AS first_total, max(total) AS last_total
FROM orders WHERE customer_id IS NOT NULL GROUP BY customer_id;
