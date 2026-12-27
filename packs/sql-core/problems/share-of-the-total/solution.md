## Two windows over one result

```sql
WITH sold AS (
  SELECT p.id, p.name, sum(i.quantity * i.unit_price) AS revenue
  FROM products p
  JOIN order_items i ON i.product_id = p.id
  GROUP BY p.id
)
SELECT
  name,
  revenue,
  round(100 * revenue / sum(revenue) OVER (), 1) AS share,
  round(100 * sum(revenue) OVER (ORDER BY revenue DESC, id) / sum(revenue) OVER (), 1) AS running_share
FROM sold
ORDER BY revenue DESC, id;
```

- **`OVER ()`** is a window with all the rows in it. It gives the whole, without grouping the rows away.
- **`OVER (ORDER BY …)`** ends at the current row, so it is the sum so far. The `id` breaks a tie: rows that are
  equal in the order are added together, and both would show the higher number.
- **Round last.** Three shares of 33.3 add up to 99.9, but the exact sums end at 100.0.
