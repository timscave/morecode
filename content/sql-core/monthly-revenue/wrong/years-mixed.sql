SELECT min(date_trunc('month', ordered_at))::date AS month, count(*) AS orders, sum(total) AS revenue
FROM orders WHERE status = 'paid'
GROUP BY extract(month FROM ordered_at)
ORDER BY month;
