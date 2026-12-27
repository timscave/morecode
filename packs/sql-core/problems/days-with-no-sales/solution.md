## Make all the days, keep the empty ones

A query can only return what is in a table, and a missing day is not. So make a calendar, from the first sale to the
last, and look for the days without a partner.

```sql
WITH sales AS (
  SELECT DISTINCT ordered_at::date AS day
  FROM orders
  WHERE status = 'paid'
)
SELECT d::date AS day
FROM generate_series(
  (SELECT min(day) FROM sales),
  (SELECT max(day) FROM sales),
  INTERVAL '1 day'
) d
WHERE NOT EXISTS (SELECT 1 FROM sales WHERE sales.day = d::date)
ORDER BY day;
```

- Take the first and last day from the **sales**, not from all the orders. A cancelled order at the start would make
  the calendar too long.
- With no sale, both ends are NULL, and `generate_series` gives no row.
- Compare days with days. `ordered_at = d` would only find orders at midnight.

## From one sale to the next

`lead` finds the next day with a sale. Whatever lies between the two is missing.

```sql
WITH sales AS (
  SELECT day, lead(day) OVER (ORDER BY day) AS next_day
  FROM (SELECT DISTINCT ordered_at::date AS day FROM orders WHERE status = 'paid') days
)
SELECT missing::date AS day
FROM sales
CROSS JOIN LATERAL generate_series(day + 1, next_day - 1, INTERVAL '1 day') missing
ORDER BY day;
```
