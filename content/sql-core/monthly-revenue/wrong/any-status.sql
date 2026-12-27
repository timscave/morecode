SELECT date_trunc('month', ordered_at)::date AS month, count(*) AS orders, sum(total) AS revenue
FROM orders GROUP BY 1 ORDER BY month;
