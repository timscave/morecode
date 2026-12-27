+++
title = "Duplicates and latest rows"
topics = ["Interview patterns"]
order = 4
problems = ["duplicate-customers"]
+++

"Find those who are there twice" and "keep only the newest" are one question: put equal rows in a group, and choose one from each.

![Customers are numbered inside each group of equal addresses; number 1 stays and the others go](visuals/sql-dedupe.json)

## First decide what equal means

`rosa@mail.test` and `ROSA@mail.test` are one person, and two texts. Clean the value first, as in [Text](wiki:sql-text). Then see what is there
more than once:

```sql example
SELECT lower(email) AS address, count(*) AS customers, array_agg(id ORDER BY id) AS ids
FROM customers
WHERE email IS NOT NULL
GROUP BY lower(email)
HAVING count(*) > 1
ORDER BY address;
```

| address | customers | ids |
|---|---|---|
| rosa@mail.test | 2 | {1,5} |

**Leave out NULL.** `GROUP BY` and `PARTITION BY` put all NULLs in one group, and everybody with no address would be one person.

## Number them, and keep number 1

```sql example
SELECT id, name, address, place
FROM (
  SELECT
    id,
    name,
    lower(email) AS address,
    row_number() OVER (PARTITION BY lower(email) ORDER BY id) AS place
  FROM customers
  WHERE email IS NOT NULL
) numbered
ORDER BY address, place;
```

| id | name | address | place |
|---|---|---|---|
| 2 | Bram | bram@post.test | 1 |
| 4 | Dario | dario@mail.test | 1 |
| 1 | Rosa | rosa@mail.test | 1 |
| 5 | Rosa | rosa@mail.test | 2 |

`place = 1` are the rows to keep, and `place > 1` those that are too many. What stands in the `ORDER BY` decides which one stays: `id` for
the oldest, `created_at DESC` for the newest.

## The latest row of each

The same with a time. This is what somebody last did on each problem:

```sql example
SELECT learner_id, problem_id, status
FROM (
  SELECT
    learner_id,
    problem_id,
    status,
    row_number() OVER (
      PARTITION BY learner_id, problem_id
      ORDER BY submitted_at DESC, id DESC
    ) AS place
  FROM submissions
) numbered
WHERE place = 1
ORDER BY learner_id, problem_id;
```

| learner_id | problem_id | status |
|---|---|---|
| 1 | 1 | accepted |
| 1 | 2 | accepted |
| 1 | 3 | accepted |
| 1 | 4 | accepted |
| 2 | 1 | accepted |
| 2 | 4 | NULL |
| 3 | 1 | accepted |
| 3 | 4 | time limit |

`id DESC` decides when two have the same time. More ways to write it are in [Top N per group](wiki:sql-top-n-per-group).

> **More detail.**
>
> To take the duplicates out for good, you delete the numbers above 1. Look at them with a `SELECT` first.
>
> ```sql fragment
> DELETE FROM customers
> WHERE id IN (SELECT id FROM numbered WHERE place > 1);
> ```
>
> Then keep them from coming back: `CREATE UNIQUE INDEX ON customers (lower(email))`. Rows of other tables that point to a deleted customer
> have to be moved to the one that stays first.

## Common mistakes

- **`DISTINCT` to remove duplicates.** It only drops rows that are equal in every column, and here the ids differ.
- **`max(submitted_at)` with `max(status)`.** The two can come from different rows. Number the rows to get one of them whole.
- **Filtering before numbering.** With `WHERE status = 'accepted'` inside, you get the latest accepted one, which is not the same as the latest one
  if it was accepted.
