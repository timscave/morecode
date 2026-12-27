## Add up the paid items, then join

The sales of each product first, as a query of their own. In there, inner joins are fine: only paid items
matter. The outer query keeps all the categories.

```sql
SELECT p.category, COALESCE(sum(s.amount), 0) AS revenue
FROM products p
LEFT JOIN (
  SELECT i.product_id, i.quantity * i.unit_price AS amount
  FROM order_items i
  JOIN orders o ON o.id = i.order_id
  WHERE o.status = 'paid'
) s ON s.product_id = p.id
GROUP BY p.category
ORDER BY revenue DESC, p.category;
```

## A condition inside the sum

With two left joins every item is still there, paid or not. So say in the sum which ones count.

```sql
SELECT
  p.category,
  COALESCE(sum(i.quantity * i.unit_price) FILTER (WHERE o.status = 'paid'), 0) AS revenue
FROM products p
LEFT JOIN order_items i ON i.product_id = p.id
LEFT JOIN orders o ON o.id = i.order_id
GROUP BY p.category
ORDER BY revenue DESC, p.category;
```

- `AND o.status = 'paid'` in the second join, and nothing else, adds up the cancelled items as well: the
  order is gone, but the item stays.
- `WHERE o.status = 'paid'` loses the categories that sold nothing.
- `ORDER BY revenue DESC` would put NULL on top, were it not for the `COALESCE`.
