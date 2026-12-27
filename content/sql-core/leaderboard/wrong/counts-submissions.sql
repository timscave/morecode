SELECT rank() OVER (ORDER BY count(*) DESC) AS place, l.name, count(*) AS solved
FROM learners l JOIN submissions s ON s.learner_id = l.id
WHERE s.status = 'accepted'
GROUP BY l.id
ORDER BY place, l.id;
