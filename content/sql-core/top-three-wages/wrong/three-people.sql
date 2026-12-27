SELECT role, name, hourly_wage FROM (
  SELECT *, row_number() OVER (PARTITION BY role ORDER BY hourly_wage DESC, id) AS place
  FROM staff WHERE hourly_wage IS NOT NULL
) r WHERE place <= 3;
