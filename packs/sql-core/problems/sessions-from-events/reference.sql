WITH marked AS (
  SELECT
    id,
    learner_id,
    happened_at,
    CASE
      WHEN happened_at - lag(happened_at) OVER (PARTITION BY learner_id ORDER BY happened_at, id)
        <= INTERVAL '30 minutes'
      THEN 0
      ELSE 1
    END AS starts
  FROM events
),
numbered AS (
  SELECT
    learner_id,
    happened_at,
    sum(starts) OVER (PARTITION BY learner_id ORDER BY happened_at, id) AS session
  FROM marked
)
SELECT
  learner_id,
  session,
  min(happened_at) AS started_at,
  max(happened_at) AS ended_at,
  count(*) AS events
FROM numbered
GROUP BY learner_id, session
ORDER BY learner_id, session;
