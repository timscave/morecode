SELECT id, title, topic, minutes
FROM problems p
WHERE minutes = (SELECT max(minutes) FROM problems s WHERE s.topic = p.topic);
