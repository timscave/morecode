SELECT count(*) AS peak, s.started_at AS reached_at
FROM (SELECT DISTINCT started_at FROM study_sessions) s
JOIN study_sessions o ON o.started_at <= s.started_at AND (o.ended_at > s.started_at OR o.ended_at IS NULL)
GROUP BY s.started_at ORDER BY peak DESC, reached_at DESC LIMIT 1;
