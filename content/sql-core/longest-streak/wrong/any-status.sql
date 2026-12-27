WITH days AS (SELECT DISTINCT learner_id, submitted_at::date AS day FROM submissions),
numbered AS (
  SELECT learner_id, day - row_number() OVER (PARTITION BY learner_id ORDER BY day)::integer AS streak FROM days
)
SELECT learner_id, max(n) AS longest_streak
FROM (SELECT learner_id, count(*) AS n FROM numbered GROUP BY learner_id, streak) s GROUP BY learner_id;
