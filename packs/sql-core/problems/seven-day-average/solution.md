## A frame in days

```sql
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
```

- **`RANGE`, not `ROWS`.** When the café was closed on Wednesday, six rows back are more than six days. `RANGE`
  takes the rows whose day is at most 6 days earlier, however many there are.
- **`sum(…) / 7`, not `avg(…)`.** The average would divide by the number of days that have a row.

## Fill the gaps first

You can also make a row for every day, and then count rows. `generate_series` gives the days
([Dates and buckets](wiki:sql-dates-and-buckets)).

```sql
WITH daily AS (
  SELECT ordered_at::date AS day, sum(total) AS revenue
  FROM orders
  WHERE status = 'paid'
  GROUP BY ordered_at::date
),
filled AS (
  SELECT d::date AS day, daily.revenue
  FROM generate_series((SELECT min(day) FROM daily), (SELECT max(day) FROM daily), INTERVAL '1 day') d
  LEFT JOIN daily ON daily.day = d::date
),
averaged AS (
  SELECT
    day,
    revenue,
    round(sum(revenue) OVER (ORDER BY day ROWS 6 PRECEDING) / 7, 2) AS week_average
  FROM filled
)
SELECT day, revenue, week_average
FROM averaged
WHERE revenue IS NOT NULL
ORDER BY day;
```

The days without a sale go away at the very end. Drop them earlier, and the window has gaps again.
