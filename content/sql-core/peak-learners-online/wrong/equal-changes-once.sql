WITH c AS (
  SELECT started_at AS m, 1 AS d FROM study_sessions
  UNION SELECT ended_at, -1 FROM study_sessions WHERE ended_at IS NOT NULL
), g AS (SELECT m, sum(d) AS d FROM c GROUP BY m),
o AS (SELECT m, sum(d) OVER (ORDER BY m) AS n FROM g)
SELECT n AS peak, m AS reached_at FROM o ORDER BY n DESC, m LIMIT 1;
