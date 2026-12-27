SELECT city
FROM (SELECT DISTINCT name, city FROM learners) people
WHERE city IS NOT NULL
ORDER BY city;
