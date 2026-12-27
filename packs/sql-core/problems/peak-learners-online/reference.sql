WITH changes AS (
  SELECT started_at AS moment, 1 AS change
  FROM study_sessions
  UNION ALL
  SELECT ended_at, -1
  FROM study_sessions
  WHERE ended_at IS NOT NULL
),
moments AS (
  SELECT moment, sum(change) AS change
  FROM changes
  GROUP BY moment
),
online AS (
  SELECT moment, sum(change) OVER (ORDER BY moment) AS learners
  FROM moments
)
SELECT learners AS peak, moment AS reached_at
FROM online
ORDER BY learners DESC, moment
LIMIT 1;
