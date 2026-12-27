SELECT learner_id, (extract(epoch FROM sum(ended_at - started_at)) / 60)::integer AS minutes,
  ceil(4 * cume_dist() OVER (ORDER BY sum(ended_at - started_at) DESC))::integer AS quartile
FROM study_sessions WHERE ended_at IS NOT NULL
GROUP BY learner_id ORDER BY minutes DESC, learner_id;
