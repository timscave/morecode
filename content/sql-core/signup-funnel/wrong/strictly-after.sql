WITH v AS (SELECT learner_id, min(happened_at) AS t FROM events WHERE name = 'visited' GROUP BY 1),
s AS (SELECT e.learner_id, min(happened_at) AS t FROM v JOIN events e ON e.learner_id = v.learner_id AND e.happened_at > v.t WHERE name = 'signed_up' GROUP BY 1),
r AS (SELECT e.learner_id, min(happened_at) AS t FROM s JOIN events e ON e.learner_id = s.learner_id AND e.happened_at > s.t WHERE name = 'first_run' GROUP BY 1),
f AS (SELECT e.learner_id, min(happened_at) AS t FROM r JOIN events e ON e.learner_id = r.learner_id AND e.happened_at > r.t WHERE name = 'first_solve' GROUP BY 1)
SELECT (SELECT count(*) FROM v) AS visited, (SELECT count(*) FROM s) AS signed_up,
  (SELECT count(*) FROM r) AS first_run, (SELECT count(*) FROM f) AS first_solve;
