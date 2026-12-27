## Everything, divided by the number of orders

The money of all the rows, shared out over the orders and not over the rows.

```sql
SELECT round(
  sum(quantity * unit_price) / NULLIF(count(DISTINCT order_id), 0),
  2
) AS average_basket
FROM order_items;
```

- `count(DISTINCT order_id)` is the number of orders, however many rows each one has.
- With no rows, the sum is NULL and the count is 0. PostgreSQL gives NULL for NULL divided by 0, but a
  0 below the line is worth guarding against, and `NULLIF` says that you thought of it.
- Round once, at the end. Rounding each order first can move the result by a cent.

## First the orders, then their average

You can also do it as you would say it: the cost of each order, and then the average of those. The first
query goes into the `FROM` of the second one, as a [subquery](wiki:sql-subqueries).

```sql
SELECT round(avg(cost), 2) AS average_basket
FROM (
  SELECT sum(quantity * unit_price) AS cost
  FROM order_items
  GROUP BY order_id
) baskets;
```
