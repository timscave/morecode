WITH days AS (
  SELECT DISTINCT learner_id, submitted_at::date AS day
  FROM submissions
  WHERE status = 'accepted'
),
numbered AS (
  SELECT
    learner_id,
    day - row_number() OVER (PARTITION BY learner_id ORDER BY day)::integer AS streak
  FROM days
),
streaks AS (
  SELECT learner_id, count(*) AS length
  FROM numbered
  GROUP BY learner_id, streak
)
SELECT learner_id, max(length) AS longest_streak
FROM streaks
GROUP BY learner_id;
