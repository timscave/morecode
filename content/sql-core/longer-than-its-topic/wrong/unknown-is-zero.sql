SELECT id, title, topic, minutes
FROM problems p
WHERE minutes > (SELECT avg(COALESCE(minutes, 0)) FROM problems s WHERE s.topic = p.topic);
