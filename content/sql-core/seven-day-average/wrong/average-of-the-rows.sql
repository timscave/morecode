WITH daily AS (
  SELECT ordered_at::date AS day, sum(total) AS revenue FROM orders WHERE status = 'paid' GROUP BY 1
)
SELECT day, revenue,
  round(avg(revenue) OVER (ORDER BY day RANGE BETWEEN INTERVAL '6 days' PRECEDING AND CURRENT ROW), 2) AS week_average
FROM daily ORDER BY day;
