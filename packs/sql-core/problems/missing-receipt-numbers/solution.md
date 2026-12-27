## Look at the next number

```sql
SELECT id + 1 AS first_missing, next_id - 1 AS last_missing
FROM (
  SELECT id, lead(id) OVER (ORDER BY id) AS next_id
  FROM orders
) numbered
WHERE next_id > id + 1
ORDER BY first_missing;
```

The last id has no next one. `next_id` is NULL there, the comparison is unknown, and the row is dropped, which is right:
nothing after the largest number is missing.

## Make all the numbers

You can also make every number with `generate_series`, keep those that no order has, and then put neighbours together
with the trick of the [longest streak](wiki:sql-gaps-and-islands).

```sql
WITH missing AS (
  SELECT n
  FROM generate_series((SELECT min(id) FROM orders), (SELECT max(id) FROM orders)) n
  WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.id = n)
)
SELECT min(n) AS first_missing, max(n) AS last_missing
FROM (SELECT n, n - row_number() OVER (ORDER BY n) AS stretch FROM missing) grouped
GROUP BY stretch
ORDER BY first_missing;
```

It is more work. When two orders are a million numbers apart, it makes a million rows, and the first query makes none.
