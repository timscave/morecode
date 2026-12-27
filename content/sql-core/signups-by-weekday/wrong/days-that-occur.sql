SELECT extract(isodow FROM joined_on)::integer AS weekday, count(*) AS signups
FROM learners GROUP BY 1 ORDER BY 1;
