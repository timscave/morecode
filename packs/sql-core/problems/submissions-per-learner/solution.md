## One group for each learner

`GROUP BY learner_id` puts the rows of a learner together, and every aggregate then gives one value for
the whole group.

```sql
SELECT learner_id, count(*) AS attempts, max(submitted_at) AS last_at
FROM submissions
GROUP BY learner_id
ORDER BY attempts DESC, learner_id;
```

Besides aggregates, `SELECT` may name only what you group by. Every other column has several values in
one group, and PostgreSQL would not know which one you mean.
