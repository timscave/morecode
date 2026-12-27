SELECT role, name, hourly_wage
FROM (
  SELECT
    role,
    name,
    hourly_wage,
    dense_rank() OVER (PARTITION BY role ORDER BY hourly_wage DESC) AS place
  FROM staff
  WHERE hourly_wage IS NOT NULL
) ranked
WHERE place <= 3;
