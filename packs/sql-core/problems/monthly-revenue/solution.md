## Cut down to the month

`date_trunc` sets everything below the month to its start: `2026-03-17 09:12:00` becomes `2026-03-01 00:00:00`. All
the moments of one month are then equal.

```sql
SELECT
  date_trunc('month', ordered_at)::date AS month,
  count(*) AS orders,
  sum(total) AS revenue
FROM orders
WHERE status = 'paid'
GROUP BY date_trunc('month', ordered_at)
ORDER BY month;
```

- `::date` leaves the time off. It only changes how the result looks.
- `extract(month FROM …)` alone adds up the same month of different years.
- `to_char(ordered_at, 'YYYY-MM')` groups the same way, but gives a text and not a date.
