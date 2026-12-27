## Join the table to itself

Read `staff` as two tables that happen to have the same rows: the people, and the managers.

```sql
SELECT person.name, boss.name AS manager
FROM staff person
JOIN staff boss ON boss.id = person.manager_id
WHERE person.hourly_wage > boss.hourly_wage;
```

- **An inner join is right.** Somebody without a manager has nobody to be compared with.
- **NULL needs no test.** A comparison with an unknown wage is unknown, and `WHERE` drops it.
- Good names help: with `a` and `b`, it is easy to write the comparison the wrong way round.
