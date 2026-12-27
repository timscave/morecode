## AGE

```sql
SELECT
  id,
  name,
  (extract(year FROM age(DATE '2026-07-01', joined_on)) * 12
    + extract(month FROM age(DATE '2026-07-01', joined_on)))::integer AS months
FROM learners;
```

`age` counts as people do: from 14 February to 1 July is 4 months and 17 days. The two dates go in with the later one
first. `extract` takes one part out of the result, so ask for the years and the months.

## Count the months yourself

Number the months of all time: the year times 12, plus the month. The difference is right for everybody who joined on
the 1st. For anybody else, the last month is not full yet.

```sql
SELECT
  id,
  name,
  (2026 * 12 + 7)
    - (extract(year FROM joined_on) * 12 + extract(month FROM joined_on))
    - CASE WHEN extract(day FROM joined_on) > 1 THEN 1 ELSE 0 END AS months
FROM learners;
```

The date is written into the query because the question names it. With `CURRENT_DATE` in its place, the answer would be
another one every month.
