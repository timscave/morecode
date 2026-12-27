SELECT person.name, boss.name AS manager
FROM staff person
JOIN staff boss ON boss.id = person.manager_id
WHERE person.hourly_wage >= boss.hourly_wage;
