## Seven rows first

The rows of the answer don't come from the learners, so make them, and let the learners find their day.

```sql
SELECT d.weekday, count(l.id) AS signups
FROM generate_series(1, 7) AS d(weekday)
LEFT JOIN learners l ON extract(isodow FROM l.joined_on) = d.weekday
GROUP BY d.weekday
ORDER BY d.weekday;
```

- **`count(l.id)`, not `count(*)`.** A day without a learner still has one row after the left join, with NULL in it.
  `count(*)` would say 1.
- **`isodow`, not `dow`.** Both number the days, but `dow` starts with Sunday as 0.

## Count, then fill up

```sql
WITH counted AS (
  SELECT extract(isodow FROM joined_on)::integer AS weekday, count(*) AS signups
  FROM learners
  GROUP BY 1
)
SELECT weekday, COALESCE(signups, 0) AS signups
FROM generate_series(1, 7) AS d(weekday)
LEFT JOIN counted USING (weekday)
ORDER BY weekday;
```
