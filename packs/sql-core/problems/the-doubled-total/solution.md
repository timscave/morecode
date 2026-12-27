## Add up first, then join

Items and payments have nothing to do with each other, except that they belong to the same order. In one
join, an order with 2 items and 2 payments has 4 rows, and every amount is in there twice.

Bring each side down to one row for an order. After that a join can't repeat anything.

```sql
SELECT
  o.id AS order_id,
  COALESCE(i.billed, 0) AS billed,
  COALESCE(p.paid, 0) AS paid
FROM orders o
LEFT JOIN (
  SELECT order_id, sum(quantity * unit_price) AS billed
  FROM order_items
  GROUP BY order_id
) i ON i.order_id = o.id
LEFT JOIN (
  SELECT order_id, sum(amount) AS paid
  FROM payments
  GROUP BY order_id
) p ON p.order_id = o.id
WHERE o.status <> 'cancelled'
ORDER BY o.id;
```

## A value for each order

The two sums can also be worked out for each order, each in brackets of its own.

```sql
SELECT
  o.id AS order_id,
  COALESCE((SELECT sum(i.quantity * i.unit_price) FROM order_items i WHERE i.order_id = o.id), 0) AS billed,
  COALESCE((SELECT sum(p.amount) FROM payments p WHERE p.order_id = o.id), 0) AS paid
FROM orders o
WHERE o.status <> 'cancelled'
ORDER BY o.id;
```

`sum(DISTINCT p.amount)` looks like a shortcut. It works until two friends pay 7.00 each, and then half of
the money is gone.
