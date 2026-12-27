SELECT person.name, boss.name AS manager
FROM staff person
JOIN staff boss ON person.hourly_wage > boss.hourly_wage;
