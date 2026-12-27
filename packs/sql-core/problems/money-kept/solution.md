## COALESCE inside CASE

Any sum with a NULL in it is NULL: the total minus an unknown amount is unknown. Here NULL means that
nothing was given back, so say so with `COALESCE(refunded, 0)`.

```sql
SELECT
  id,
  CASE WHEN status = 'cancelled' THEN 0 ELSE total - COALESCE(refunded, 0) END AS kept
FROM orders;
```

- The `COALESCE` goes around `refunded` alone. `COALESCE(total - refunded, 0)` would say that the café
  kept nothing of every order without a refund.
- Don't test for `status = 'refunded'`. The amount already says how much was given back.
