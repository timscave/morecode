## NTILE

`ntile(4)` shares the rows out over four numbered parts, in the order of the window. When there are 10 rows,
the parts have 3, 3, 2 and 2, just as the statement asks.

```sql
SELECT
  learner_id,
  (extract(epoch FROM sum(ended_at - started_at)) / 60)::integer AS minutes,
  ntile(4) OVER (ORDER BY sum(ended_at - started_at) DESC, learner_id) AS quartile
FROM study_sessions
WHERE ended_at IS NOT NULL
GROUP BY learner_id
ORDER BY minutes DESC, learner_id;
```

- `extract(epoch FROM …)` gives the whole length in seconds. `extract(minute FROM …)` would give the minutes on
  the clock only: 15 for an hour and a quarter.
- **`ntile` counts rows, not values.** Two learners with the same minutes can land in two parts, which is why the
  order needs a second column.
- With 3 learners, the parts are 1, 2 and 3, and there is no fourth.
