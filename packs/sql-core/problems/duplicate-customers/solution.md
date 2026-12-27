## The smallest id of the group, on each row

```sql
SELECT id, keep_id
FROM (
  SELECT
    id,
    min(id) OVER (PARTITION BY lower(trim(email))) AS keep_id
  FROM customers
  WHERE email IS NOT NULL
) grouped
WHERE id <> keep_id
ORDER BY id;
```

- **NULL is a trap.** `PARTITION BY` and `GROUP BY` put all NULLs together, so without the filter everybody with no address
  would be one person.
- A row is a duplicate when it is not the smallest of its group. If a person is there three times, both later rows point to
  the first one.

## Join with the groups

```sql
SELECT c.id, kept.keep_id
FROM customers c
JOIN (
  SELECT lower(trim(email)) AS address, min(id) AS keep_id
  FROM customers
  GROUP BY lower(trim(email))
) kept ON kept.address = lower(trim(c.email))
WHERE c.id <> kept.keep_id
ORDER BY c.id;
```

Here nothing has to be said about NULL. It is a group of its own, but a join on `NULL = NULL` never finds it.
