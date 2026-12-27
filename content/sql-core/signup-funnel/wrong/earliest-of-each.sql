WITH t AS (
  SELECT learner_id,
    min(happened_at) FILTER (WHERE name = 'visited') AS a,
    min(happened_at) FILTER (WHERE name = 'signed_up') AS b,
    min(happened_at) FILTER (WHERE name = 'first_run') AS c,
    min(happened_at) FILTER (WHERE name = 'first_solve') AS d
  FROM events GROUP BY learner_id
)
SELECT count(a) AS visited, count(*) FILTER (WHERE b >= a) AS signed_up,
  count(*) FILTER (WHERE b >= a AND c >= b) AS first_run,
  count(*) FILTER (WHERE b >= a AND c >= b AND d >= c) AS first_solve
FROM t;
