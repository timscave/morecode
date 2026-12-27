SELECT (
  SELECT DISTINCT hourly_wage
  FROM staff
  WHERE hourly_wage IS NOT NULL
  ORDER BY hourly_wage DESC
  LIMIT 1 OFFSET 1
) AS wage;
