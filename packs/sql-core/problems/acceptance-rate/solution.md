## Part and whole

Take away what is not judged yet, and count the rest twice: the accepted ones, and all.

```sql
SELECT
  problem_id,
  round(100.0 * count(*) FILTER (WHERE status = 'accepted') / count(*), 1) AS rate
FROM submissions
WHERE status IS NOT NULL
GROUP BY problem_id
ORDER BY rate, problem_id;
```

- **`100.0`, not `100`.** With whole numbers only, `100 * 2 / 3` is 66, and `2 / 3 * 100` is even 0.
- **`WHERE`** fits here, because both counts leave the same rows out. It also drops a problem with
  nothing judged, which would divide by 0.

## An average of ones and zeros

The share of the rows that pass a test is the average of 1 for each that does and 0 for each that
does not. It is short, and no division is left to get wrong.

```sql
SELECT
  problem_id,
  round(100 * avg(CASE WHEN status = 'accepted' THEN 1 ELSE 0 END), 1) AS rate
FROM submissions
WHERE status IS NOT NULL
GROUP BY problem_id
ORDER BY rate, problem_id;
```
