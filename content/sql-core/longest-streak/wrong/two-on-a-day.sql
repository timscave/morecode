WITH numbered AS (
  SELECT learner_id,
    submitted_at::date - row_number() OVER (PARTITION BY learner_id ORDER BY submitted_at)::integer AS streak
  FROM submissions WHERE status = 'accepted'
)
SELECT learner_id, max(n) AS longest_streak
FROM (SELECT learner_id, count(*) AS n FROM numbered GROUP BY learner_id, streak) s GROUP BY learner_id;
