SELECT DISTINCT ON (customer_id) customer_id,
  first_value(total) OVER (PARTITION BY customer_id ORDER BY ordered_at, id) AS first_total,
  last_value(total) OVER (PARTITION BY customer_id ORDER BY ordered_at, id) AS last_total
FROM orders WHERE customer_id IS NOT NULL
ORDER BY customer_id, ordered_at, id;
