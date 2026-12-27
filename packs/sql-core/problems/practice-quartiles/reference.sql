SELECT
  learner_id,
  (extract(epoch FROM sum(ended_at - started_at)) / 60)::integer AS minutes,
  ntile(4) OVER (ORDER BY sum(ended_at - started_at) DESC, learner_id) AS quartile
FROM study_sessions
WHERE ended_at IS NOT NULL
GROUP BY learner_id
ORDER BY minutes DESC, learner_id;
