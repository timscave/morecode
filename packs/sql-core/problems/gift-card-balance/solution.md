## A running total

With an `ORDER BY` in the window, the sum goes from the first row of the partition to the current one.

```sql
SELECT
  id,
  customer_id,
  amount,
  sum(amount) OVER (PARTITION BY customer_id ORDER BY moved_at, id) AS balance
FROM card_movements
ORDER BY customer_id, moved_at, id;
```

**Why `id` belongs in the window.** By default the frame goes up to the current row *and every row that is
equal in the order*. With `ORDER BY moved_at` alone, two movements at 09:00 would both show the balance after
the two of them. The `id` makes every row different.

`ROWS UNBOUNDED PRECEDING` also stops at the current row, but does not say which of the two at 09:00 comes
first. So the `id` is needed all the same.

## Without a window

Add up all the movements of the card that are not later.

```sql
SELECT m.id, m.customer_id, m.amount, sum(earlier.amount) AS balance
FROM card_movements m
JOIN card_movements earlier
  ON earlier.customer_id = m.customer_id
  AND (earlier.moved_at, earlier.id) <= (m.moved_at, m.id)
GROUP BY m.id
ORDER BY m.customer_id, m.moved_at, m.id;
```

It is right, and slow: the last of 1,000 movements is joined with all 1,000.
