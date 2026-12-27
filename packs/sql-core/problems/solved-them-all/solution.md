## Compare two counts

If a learner has solved as many different problems as there are, they have solved all of them.

```sql
SELECT learner_id
FROM submissions
WHERE status = 'accepted'
GROUP BY learner_id
HAVING count(DISTINCT problem_id) = (SELECT count(*) FROM problems);
```

- **`DISTINCT`** matters. Somebody who solved one problem three times has three rows, and has not solved
  three problems.
- It works because `problem_id` always names a row of `problems`. If it could name something else, you
  would have to [join](wiki:sql-inner-and-outer-joins) the two first.

"All of them" questions come up a lot. The other way to read them is "there is none that is missing",
which needs a [subquery](wiki:sql-subqueries):

## No problem without a solve

```sql
SELECT DISTINCT learner_id
FROM submissions s
WHERE NOT EXISTS (
  SELECT 1
  FROM problems p
  WHERE NOT EXISTS (
    SELECT 1
    FROM submissions done
    WHERE done.learner_id = s.learner_id
      AND done.problem_id = p.id
      AND done.status = 'accepted'
  )
);
```

Read it from the inside: there is no problem for which there is no accepted submission by this learner.
