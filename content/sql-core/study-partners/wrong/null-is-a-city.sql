SELECT a.name AS first, b.name AS second, a.city
FROM learners a
JOIN learners b ON b.city IS NOT DISTINCT FROM a.city AND a.id < b.id
ORDER BY a.city, a.id, b.id;
