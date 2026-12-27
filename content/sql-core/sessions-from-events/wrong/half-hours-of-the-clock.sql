WITH n AS (
  SELECT learner_id, happened_at, dense_rank() OVER (
    PARTITION BY learner_id ORDER BY floor(extract(epoch FROM happened_at) / 1800)) AS session
  FROM events
)
SELECT learner_id, session, min(happened_at) AS started_at, max(happened_at) AS ended_at, count(*) AS events
FROM n GROUP BY learner_id, session ORDER BY learner_id, session;
