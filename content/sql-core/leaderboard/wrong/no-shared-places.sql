SELECT row_number() OVER (ORDER BY count(DISTINCT s.problem_id) DESC, l.id) AS place, l.name,
  count(DISTINCT s.problem_id) AS solved
FROM learners l JOIN submissions s ON s.learner_id = l.id
WHERE s.status = 'accepted'
GROUP BY l.id
ORDER BY place, l.id;
