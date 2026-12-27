SELECT
  date_trunc('month', ordered_at)::date AS month,
  count(*) AS orders,
  sum(total) AS revenue
FROM orders
WHERE status = 'paid'
GROUP BY date_trunc('month', ordered_at)
ORDER BY month;
