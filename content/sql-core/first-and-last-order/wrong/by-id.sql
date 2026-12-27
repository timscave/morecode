SELECT DISTINCT customer_id,
  first_value(total) OVER (PARTITION BY customer_id ORDER BY id) AS first_total,
  first_value(total) OVER (PARTITION BY customer_id ORDER BY id DESC) AS last_total
FROM orders WHERE customer_id IS NOT NULL;
