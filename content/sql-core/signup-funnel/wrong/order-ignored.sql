SELECT
  count(DISTINCT learner_id) FILTER (WHERE name = 'visited') AS visited,
  count(DISTINCT learner_id) FILTER (WHERE name = 'signed_up') AS signed_up,
  count(DISTINCT learner_id) FILTER (WHERE name = 'first_run') AS first_run,
  count(DISTINCT learner_id) FILTER (WHERE name = 'first_solve') AS first_solve
FROM events;
