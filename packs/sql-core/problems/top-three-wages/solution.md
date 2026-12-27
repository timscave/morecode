## Number inside, filter outside

`dense_rank` gives equal wages the same number and leaves no gap after them. So the numbers 1, 2 and 3 are
exactly the three highest different wages.

```sql
SELECT role, name, hourly_wage
FROM (
  SELECT
    role,
    name,
    hourly_wage,
    dense_rank() OVER (PARTITION BY role ORDER BY hourly_wage DESC) AS place
  FROM staff
  WHERE hourly_wage IS NOT NULL
) ranked
WHERE place <= 3;
```

- **`PARTITION BY`** starts the numbering again for each role.
- **NULL sorts first** with `DESC`. Without the filter, somebody without a wage takes place 1.
- With `rank`, two people at the top are followed by place 3, and the third wage is left out.
  `row_number` even drops one of two people who earn the same.

## Count the wages above

Somebody is in if fewer than three different wages of their role are higher.

```sql
SELECT role, name, hourly_wage
FROM staff s
WHERE hourly_wage IS NOT NULL
  AND (
    SELECT count(DISTINCT higher.hourly_wage)
    FROM staff higher
    WHERE higher.role = s.role AND higher.hourly_wage > s.hourly_wage
  ) < 3;
```
