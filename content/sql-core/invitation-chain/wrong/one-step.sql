SELECT l.name, COALESCE(h.name, l.name) AS started_by, CASE WHEN h.id IS NULL THEN 0 ELSE 1 END AS steps
FROM learners l
LEFT JOIN learners h ON h.id = l.invited_by
ORDER BY l.id;
