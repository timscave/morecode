## One result, read twice

```sql
WITH spending AS (
  SELECT customer_id, sum(total) AS spent
  FROM orders
  WHERE status = 'paid' AND customer_id IS NOT NULL
  GROUP BY customer_id
)
SELECT c.id, c.name, s.spent
FROM spending s
JOIN customers c ON c.id = s.customer_id
WHERE s.spent > (SELECT avg(spent) FROM spending)
ORDER BY s.spent DESC, c.id;
```

- **`avg(spent)`, not `avg(total)`.** The second one is the average order. Somebody with many small orders
  spent a lot and never had a large one.
- **The walk-ins** would be one very good customer if you grouped NULL as well, and would push the average
  up. The join drops them from the answer, but not from the average, so filter them out first.
- `WHERE spent > avg(spent)` is an error. An aggregate has no place in `WHERE`, but a query in brackets has.
