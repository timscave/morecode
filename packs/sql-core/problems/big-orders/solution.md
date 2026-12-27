## Two conditions

`WHERE` looks at one row at a time and keeps it when the whole condition is true. `AND` asks for both
halves.

```sql
SELECT id, customer_id, total
FROM orders
WHERE status = 'paid' AND total >= 50;
```

- Text goes in single quotes. `"paid"` in double quotes would be the name of a column.
- "50.00 or more" includes 50.00 itself, so the comparison is `>=`.
- Name the columns you were asked for. `SELECT *` would also return `status`, and that is another answer.
