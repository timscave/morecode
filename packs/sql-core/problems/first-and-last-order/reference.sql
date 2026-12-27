SELECT
  customer_id,
  max(total) FILTER (WHERE from_start = 1) AS first_total,
  max(total) FILTER (WHERE from_end = 1) AS last_total
FROM (
  SELECT
    customer_id,
    total,
    row_number() OVER (PARTITION BY customer_id ORDER BY ordered_at, id) AS from_start,
    row_number() OVER (PARTITION BY customer_id ORDER BY ordered_at DESC, id DESC) AS from_end
  FROM orders
  WHERE customer_id IS NOT NULL
) numbered
GROUP BY customer_id;
