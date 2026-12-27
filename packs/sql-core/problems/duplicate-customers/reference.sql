SELECT id, keep_id
FROM (
  SELECT
    id,
    min(id) OVER (PARTITION BY lower(trim(email))) AS keep_id
  FROM customers
  WHERE email IS NOT NULL
) grouped
WHERE id <> keep_id
ORDER BY id;
