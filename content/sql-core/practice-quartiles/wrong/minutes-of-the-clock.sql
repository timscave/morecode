SELECT learner_id, extract(minute FROM sum(ended_at - started_at))::integer AS minutes,
  ntile(4) OVER (ORDER BY sum(ended_at - started_at) DESC, learner_id) AS quartile
FROM study_sessions WHERE ended_at IS NOT NULL
GROUP BY learner_id ORDER BY sum(ended_at - started_at) DESC, learner_id;
