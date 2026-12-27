## Filter, sort, cut

The clauses run in this order: `WHERE` picks the rows, `ORDER BY` sorts them, `LIMIT` takes the first
ones.

```sql
SELECT name, price
FROM products
WHERE stock > 0 AND price IS NOT NULL
ORDER BY price, id
LIMIT 3;
```

- **`id` breaks the ties.** Without it, two products at the same price may come in either order, and
  which one makes the top three is left to chance.
- You can sort by a column that you do not return.
- `NULL` sorts last here, which hides the mistake of forgetting it until fewer than three products have
  a price.
