SELECT id, title, topic, minutes
FROM problems
WHERE minutes > (SELECT avg(minutes) FROM problems);
