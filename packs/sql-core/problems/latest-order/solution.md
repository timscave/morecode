## The first row for each customer

`DISTINCT ON (…)` keeps the first row of each group, in the order of the `ORDER BY`. It is PostgreSQL's
own, and short.

```sql
SELECT DISTINCT ON (c.id) c.id AS customer_id, c.name, o.id AS order_id, o.total
FROM customers c
JOIN orders o ON o.customer_id = c.id
ORDER BY c.id, o.ordered_at DESC, o.id DESC;
```

The `ORDER BY` has to begin with what is in the brackets. The rest says which row is the first one.

## No order after it

This is plain SQL and works everywhere: keep an order if there is none by the same customer that comes later.

```sql
SELECT c.id AS customer_id, c.name, o.id AS order_id, o.total
FROM customers c
JOIN orders o ON o.customer_id = c.id
WHERE NOT EXISTS (
  SELECT 1
  FROM orders later
  WHERE later.customer_id = o.customer_id
    AND (later.ordered_at, later.id) > (o.ordered_at, o.id)
);
```

Grouping by the customer with `max(ordered_at)` and `max(total)` does not work: the two values may come
from two different orders.
