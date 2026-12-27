SELECT ordered_at::date AS month, count(*) AS orders, sum(total) AS revenue
FROM orders WHERE status = 'paid' GROUP BY 1 ORDER BY month;
