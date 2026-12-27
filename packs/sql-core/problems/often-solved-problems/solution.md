## WHERE for rows, HAVING for groups

The two conditions belong to two different steps. "Accepted" is about one row, so it goes into `WHERE`,
before the grouping. "At least 3" is about a whole group, so it goes into `HAVING`, after it.

```sql
SELECT problem_id, count(*) AS solves
FROM submissions
WHERE status = 'accepted'
GROUP BY problem_id
HAVING count(*) >= 3;
```

`HAVING solves >= 3` does not work in PostgreSQL: `HAVING` runs before `SELECT` names the column.

## Count the accepted ones only

You can also group all the rows, and let the count look at some of them.

```sql
SELECT problem_id, count(*) FILTER (WHERE status = 'accepted') AS solves
FROM submissions
GROUP BY problem_id
HAVING count(*) FILTER (WHERE status = 'accepted') >= 3;
```

This is the longer way here. It pays off when you want several counts [side by
side](wiki:sql-conditional-totals).
