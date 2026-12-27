## NOT EXISTS

Products for which there is no sale in March. All the conditions of a sale stand inside the brackets.

```sql
SELECT p.id, p.name
FROM products p
WHERE NOT EXISTS (
  SELECT 1
  FROM order_items i
  JOIN orders o ON o.id = i.order_id
  WHERE i.product_id = p.id
    AND o.status = 'paid'
    AND o.ordered_at >= '2026-03-01'
    AND o.ordered_at < '2026-04-01'
);
```

## LEFT JOIN, with the conditions in the right place

First the sales of March, then the products that found none of them.

```sql
SELECT p.id, p.name
FROM products p
LEFT JOIN (
  SELECT DISTINCT i.product_id
  FROM order_items i
  JOIN orders o ON o.id = i.order_id
  WHERE o.status = 'paid'
    AND o.ordered_at >= '2026-03-01'
    AND o.ordered_at < '2026-04-01'
) sold ON sold.product_id = p.id
WHERE sold.product_id IS NULL;
```

**Conditions on the right table belong in the join, not in the `WHERE` after it.** A product with no order
has a `status` of NULL. `WHERE status = 'paid'` drops exactly the rows that the `LEFT JOIN` kept.

**`BETWEEN '2026-03-01' AND '2026-03-31'`** stops at midnight, before the last day has begun. A half-open
range, `>=` the first day and `<` the first day of the next month, is right for every type and every month.
