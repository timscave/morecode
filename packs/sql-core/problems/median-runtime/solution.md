## The aggregate

`percentile_cont(0.5)` finds the point with half of the values on each side, and takes the average of two when it
falls between them.

```sql
SELECT
  problem_id,
  percentile_cont(0.5) WITHIN GROUP (ORDER BY runtime_ms) AS median_ms
FROM submissions
WHERE status = 'accepted' AND runtime_ms IS NOT NULL
GROUP BY problem_id;
```

Its sister `percentile_disc` always takes one of the values that are there, so for 10 and 20 it says 10 and not 15.

## By hand, with two window functions

Many databases have no such aggregate, and interviewers like to ask for this one. Number the values, keep the one
or two in the middle, and take their average.

```sql
SELECT problem_id, avg(runtime_ms) AS median_ms
FROM (
  SELECT
    problem_id,
    runtime_ms,
    row_number() OVER (PARTITION BY problem_id ORDER BY runtime_ms) AS place,
    count(*) OVER (PARTITION BY problem_id) AS n
  FROM submissions
  WHERE status = 'accepted' AND runtime_ms IS NOT NULL
) numbered
WHERE place IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY problem_id;
```

For 5 values the places are 3 and 3, and for 6 values 3 and 4. The division of whole numbers cuts the rest off, which
is just what is needed here.
