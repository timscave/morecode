WITH daily AS (
  SELECT ordered_at::date AS day, sum(total) AS revenue
  FROM orders
  WHERE status = 'paid'
  GROUP BY ordered_at::date
)
SELECT
  day,
  revenue,
  round(
    sum(revenue) OVER (ORDER BY day RANGE BETWEEN INTERVAL '6 days' PRECEDING AND CURRENT ROW) / 7,
    2
  ) AS week_average
FROM daily
ORDER BY day;
