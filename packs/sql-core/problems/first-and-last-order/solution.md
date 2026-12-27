## Number from both ends

Give each order its place from the start and from the end. The two rows you want are the ones with place 1, and
a conditional aggregate puts them next to each other.

```sql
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
```

The `max` picks from a single row. It is only there because a group needs an aggregate.

## first_value and last_value

```sql
SELECT DISTINCT
  customer_id,
  first_value(total) OVER history AS first_total,
  last_value(total) OVER history AS last_total
FROM orders
WHERE customer_id IS NOT NULL
WINDOW history AS (
  PARTITION BY customer_id
  ORDER BY ordered_at, id
  ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
);
```

- **The frame is the trap.** By default a window with an `ORDER BY` ends at the current row, so `last_value` is
  the row itself. It has to be told to go on to the end.
- Every order now carries the same three values, and `DISTINCT` leaves one row for each customer.
- `WINDOW history AS (…)` gives a window a name, so that you write it once.
