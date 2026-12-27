WITH days AS (SELECT DISTINCT learner_id, submitted_at::date AS day FROM submissions WHERE status = 'accepted'),
numbered AS (SELECT learner_id, day - row_number() OVER (ORDER BY learner_id, day)::integer AS streak FROM days),
s AS (SELECT streak, count(*) AS n FROM numbered GROUP BY streak)
SELECT d.learner_id, max(s.n) AS longest_streak
FROM numbered d JOIN s ON s.streak = d.streak GROUP BY d.learner_id;
