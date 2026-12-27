+++
title = "Recursive CTEs"
topics = ["Subqueries and CTEs"]
order = 3
problems = ["invitation-chain", "what-is-in-the-box"]
+++

A join goes one step: from a learner to who invited them. When you don't know how many steps there are, the
query has to repeat itself.

![Starting from Nour, each round finds the learners invited by those of the round before, until a round finds nobody](visuals/sql-recursion.json)

## Two halves

1. **The start**: a plain query that gives the first rows.
2. **The step**: a query that reads the rows of the **last round** and finds the next ones.

`UNION ALL` stands between them. The step runs again and again, and stops when it finds nothing.

```sql example
WITH RECURSIVE invited AS (
  SELECT id, name, 0 AS steps
  FROM learners
  WHERE id = 1
  UNION ALL
  SELECT l.id, l.name, i.steps + 1
  FROM invited i
  JOIN learners l ON l.invited_by = i.id
)
SELECT name, steps
FROM invited
ORDER BY steps, name;
```

| name | steps |
|---|---|
| Nour | 0 |
| Ivo | 1 |
| Mei | 1 |
| Lena | 2 |
| Ines | 3 |

## Down or up

The direction is in the join. `l.invited_by = i.id` goes **down**, to everybody who came through somebody.
`l.id = i.invited_by` goes **up**, to who sent the invitation:

```sql example
WITH RECURSIVE hosts AS (
  SELECT id, name, invited_by
  FROM learners
  WHERE id = 6
  UNION ALL
  SELECT l.id, l.name, l.invited_by
  FROM hosts h
  JOIN learners l ON l.id = h.invited_by
)
SELECT id, name
FROM hosts
ORDER BY id DESC;
```

| id | name |
|---|---|
| 6 | Ines |
| 4 | Lena |
| 2 | Ivo |
| 1 | Nour |

## Carry something along

Each round can take a value from the round before and change it: `steps + 1`, a path as text, or a number of
pieces times the pieces in the part.

```sql example
WITH RECURSIVE content AS (
  SELECT part_id, quantity
  FROM product_parts
  WHERE product_id = 7
  UNION ALL
  SELECT p.part_id, c.quantity * p.quantity
  FROM content c
  JOIN product_parts p ON p.product_id = c.part_id
)
SELECT p.name, sum(c.quantity) AS pieces
FROM content c
JOIN products p ON p.id = c.part_id
GROUP BY p.id
ORDER BY p.id;
```

| name | pieces |
|---|---|
| Espresso | 2 |
| Croissant | 4 |
| Rye Loaf | 1 |
| Breakfast Box | 2 |

> **More detail.**
>
> - A table of numbers or days is a recursion too: start with 1, and add 1 `WHERE n < 10`. In PostgreSQL,
>   [`generate_series`](wiki:sql-dates-and-buckets) does it for you.
> - In the step you can't use `GROUP BY` or an aggregate on the rows of the last round, and it may name the
>   CTE once only. Group in the last query.

## Common mistakes

- **A circle.** If A invited B and B invited A, it never ends. `UNION` in place of `UNION ALL` drops rows
  that were there before, which stops it as long as no column counts up. PostgreSQL also has a `CYCLE`
  clause.
- **`UNION` when equal rows are right.** Two ways to the same part with the same number are two rows, and
  `UNION` keeps one.
- **The wrong start.** With all rows to begin with, you get the chain of everybody, not of one.
- **Forgetting `RECURSIVE`**: the error says that the table does not exist.
