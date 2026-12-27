SELECT role, name, hourly_wage FROM (
  SELECT *, dense_rank() OVER (PARTITION BY role ORDER BY hourly_wage DESC) AS place
  FROM staff
) r WHERE place <= 3 AND hourly_wage IS NOT NULL;
