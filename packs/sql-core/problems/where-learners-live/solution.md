## DISTINCT

`DISTINCT` compares the rows of the result, here of one column, and keeps each once.

```sql
SELECT DISTINCT city
FROM learners
WHERE city IS NOT NULL
ORDER BY city;
```

`DISTINCT` looks at **all** the columns you select. With `SELECT DISTINCT name, city` a city comes back
once for each different name in it.

## GROUP BY

Grouping by the city makes one row for each as well. It is the way to go once you also want to count the
learners.

```sql
SELECT city
FROM learners
WHERE city IS NOT NULL
GROUP BY city
ORDER BY city;
```
