SELECT d.weekday, count(l.id) AS signups
FROM generate_series(1, 7) AS d(weekday)
LEFT JOIN learners l ON extract(dow FROM l.joined_on) + 1 = d.weekday
GROUP BY d.weekday ORDER BY d.weekday;
