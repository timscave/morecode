SELECT a.name AS first, b.name AS second, a.city
FROM learners a
JOIN learners b ON b.city = a.city AND a.name < b.name
ORDER BY a.city, a.id, b.id;
