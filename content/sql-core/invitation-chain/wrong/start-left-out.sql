WITH RECURSIVE chain AS (
  SELECT id, name, name AS started_by, 0 AS steps FROM learners WHERE invited_by IS NULL
  UNION ALL
  SELECT l.id, l.name, c.started_by, c.steps + 1 FROM chain c JOIN learners l ON l.invited_by = c.id
)
SELECT name, started_by, steps FROM chain WHERE steps > 0 ORDER BY id;
