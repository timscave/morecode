SELECT person.name, boss.name AS manager
FROM staff person
JOIN staff boss ON boss.id = person.manager_id
WHERE COALESCE(person.hourly_wage, 0) > COALESCE(boss.hourly_wage, 0);
