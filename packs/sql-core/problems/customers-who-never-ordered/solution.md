## NOT EXISTS

It says what you mean: customers for whom there is no order.

```sql
SELECT id, name, email
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id);
```

The query in brackets is asked for each customer. What it selects does not matter, only whether it finds a
row.

## LEFT JOIN, and keep what found nothing

```sql
SELECT c.id, c.name, c.email
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL;
```

Test a column that is never NULL in a real row, such as the primary key.

## The trap: NOT IN

```sql fragment
SELECT id, name, email
FROM customers
WHERE id NOT IN (SELECT customer_id FROM orders);
```

This works until the first walk-in. `4 NOT IN (1, NULL)` means "4 is not 1, and 4 is not something unknown".
The second half is unknown, so no row is ever true, and **the result is empty**. It needs
`WHERE customer_id IS NOT NULL` inside the brackets.
