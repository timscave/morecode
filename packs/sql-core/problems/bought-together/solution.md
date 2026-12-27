## Pairs, groups, names

The self join on the order makes the pairs, the group counts them, and `products` is joined twice, once
for each half.

```sql
SELECT p.name AS product, q.name AS with_product, count(*) AS orders
FROM order_items a
JOIN order_items b ON b.order_id = a.order_id AND a.product_id < b.product_id
JOIN products p ON p.id = a.product_id
JOIN products q ON q.id = b.product_id
GROUP BY p.id, q.id
HAVING count(*) >= 2
ORDER BY orders DESC, p.id, q.id;
```

- **Group by the ids.** Two different products may have the same name, and grouping by names would add them
  up. PostgreSQL lets you select `p.name` because `p.id` is the primary key of its table.
- **`count(*)` is enough**, as a product is in an order once. So each order gives a pair one row.
- An order with `n` products has `n × (n − 1) / 2` pairs. For very large orders that is a lot of rows.
