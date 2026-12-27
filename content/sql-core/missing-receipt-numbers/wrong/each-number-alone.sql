SELECT n AS first_missing, n AS last_missing
FROM generate_series((SELECT min(id) FROM orders), (SELECT max(id) FROM orders)) n
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.id = n)
ORDER BY n;
