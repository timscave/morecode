SELECT id + 1 AS first_missing, next_id - 1 AS last_missing
FROM (
  SELECT id, lead(id) OVER (ORDER BY id) AS next_id
  FROM orders
) numbered
WHERE next_id > id + 1
ORDER BY first_missing;
