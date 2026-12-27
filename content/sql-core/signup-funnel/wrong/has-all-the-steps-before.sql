WITH t AS (
  SELECT learner_id, bool_or(name = 'visited') AS a, bool_or(name = 'signed_up') AS b,
    bool_or(name = 'first_run') AS c, bool_or(name = 'first_solve') AS d
  FROM events GROUP BY learner_id
)
SELECT count(*) FILTER (WHERE a) AS visited, count(*) FILTER (WHERE a AND b) AS signed_up,
  count(*) FILTER (WHERE a AND b AND c) AS first_run, count(*) FILTER (WHERE a AND b AND c AND d) AS first_solve
FROM t;
