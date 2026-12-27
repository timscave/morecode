SELECT l.joined_on, count(*) AS learners, count(s.id) AS returned,
  round(100.0 * count(s.id) / count(*), 1) AS retention
FROM learners l LEFT JOIN submissions s ON s.learner_id = l.id AND s.submitted_at::date = l.joined_on + 7
GROUP BY l.joined_on ORDER BY l.joined_on;
