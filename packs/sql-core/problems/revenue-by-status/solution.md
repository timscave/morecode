## One sum for each column

Turning rows into columns is called a **pivot**. Group by what makes a row, and give each column its own
condition.

```sql
SELECT
  channel,
  COALESCE(sum(total) FILTER (WHERE status = 'paid'), 0) AS paid,
  COALESCE(sum(total) FILTER (WHERE status = 'refunded'), 0) AS refunded,
  COALESCE(sum(total) FILTER (WHERE status = 'cancelled'), 0) AS cancelled
FROM orders
GROUP BY channel;
```

The sum of no rows is NULL, not 0, hence the `COALESCE`.

## CASE inside the sum

`FILTER` is standard SQL, but MySQL and SQL Server don't have it. There, `CASE` turns the other rows into
0. This also takes care of the NULL, because every group has at least one row to add.

```sql
SELECT
  channel,
  sum(CASE WHEN status = 'paid' THEN total ELSE 0 END) AS paid,
  sum(CASE WHEN status = 'refunded' THEN total ELSE 0 END) AS refunded,
  sum(CASE WHEN status = 'cancelled' THEN total ELSE 0 END) AS cancelled
FROM orders
GROUP BY channel;
```

A `WHERE status = 'paid'` at the end would be wrong: it takes the rows away from all three sums.
