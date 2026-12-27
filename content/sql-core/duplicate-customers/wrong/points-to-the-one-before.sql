SELECT id, keep_id FROM (
  SELECT id, lag(id) OVER (PARTITION BY lower(trim(email)) ORDER BY id) AS keep_id
  FROM customers WHERE email IS NOT NULL
) g WHERE keep_id IS NOT NULL ORDER BY id;
