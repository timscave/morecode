SELECT id, title, topic, minutes
FROM problems p
WHERE minutes >= (SELECT avg(minutes) FROM problems s WHERE s.topic = p.topic);
