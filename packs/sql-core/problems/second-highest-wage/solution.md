## Skip the first

Each wage once, from high to low, without the first.

```sql
SELECT (
  SELECT DISTINCT hourly_wage
  FROM staff
  WHERE hourly_wage IS NOT NULL
  ORDER BY hourly_wage DESC
  LIMIT 1 OFFSET 1
) AS wage;
```

- **`DISTINCT`** is what makes two people at the top count once.
- **NULL sorts first when you sort down.** Without the filter it takes the first place, and the highest
  wage becomes "the second".
- **The outer `SELECT`** turns no row into a NULL.

## The highest below the highest

`max` of no rows is NULL and always gives one row, so there is nothing left to take care of. It also
skips NULL by itself.

```sql
SELECT max(hourly_wage) AS wage
FROM staff
WHERE hourly_wage < (SELECT max(hourly_wage) FROM staff);
```

It is the shorter one here, but it does not grow: for the fifth highest wage you want `OFFSET 4`, or a
[ranking](wiki:sql-ranking).
