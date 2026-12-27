SELECT id, title, topic, minutes
FROM problems p
WHERE minutes > (
  SELECT avg(minutes)
  FROM problems same_topic
  WHERE same_topic.topic = p.topic
);
