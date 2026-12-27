SELECT DISTINCT customer_id,
  first_value(total) OVER (PARTITION BY customer_id ORDER BY ordered_at, id) AS first_total,
  first_value(total) OVER (PARTITION BY customer_id ORDER BY ordered_at DESC, id DESC) AS last_total
FROM orders;
