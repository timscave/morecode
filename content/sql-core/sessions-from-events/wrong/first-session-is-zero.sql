WITH m AS (
  SELECT id, learner_id, happened_at, CASE WHEN happened_at - lag(happened_at)
    OVER (PARTITION BY learner_id ORDER BY happened_at, id) > INTERVAL '30 minutes' THEN 1 ELSE 0 END AS s
  FROM events
), n AS (SELECT *, sum(s) OVER (PARTITION BY learner_id ORDER BY happened_at, id) AS session FROM m)
SELECT learner_id, session, min(happened_at) AS started_at, max(happened_at) AS ended_at, count(*) AS events
FROM n GROUP BY learner_id, session ORDER BY learner_id, session;
