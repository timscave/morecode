## LEFT JOIN

`LEFT JOIN` keeps every row of the table on its left, here `orders`. An order that finds no customer gets
NULL in all the columns of `customers`.

```sql
SELECT o.id, COALESCE(c.name, 'Walk-in') AS customer, o.total
FROM orders o
LEFT JOIN customers c ON c.id = o.customer_id
ORDER BY o.id;
```

- `o` and `c` are short names for the tables. Both have an `id`, so write whose you mean.
- A plain `JOIN` is an **inner** join. It drops the orders of the walk-ins, and nothing in the result
  tells you that they are missing.
