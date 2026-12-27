+++
title = "Sorting, DISTINCT and LIMIT"
topics = ["Basics"]
order = 3
problems = ["cheapest-in-stock", "where-learners-live", "second-highest-wage"]
+++

"The three cheapest" is two steps: put the rows in order, then keep the first three.

![Products sorted by price and then by id, with the first three kept](visuals/sql-sort-and-cut.json)

## Break every tie

Two rows with the same price may come in either order. When `LIMIT` cuts between them, chance decides which
one you get.

Add columns until no two rows are equal. The primary key always does it: `ORDER BY price, id`.

## The example in code

```sql example
SELECT id, name, price
FROM products
WHERE price IS NOT NULL
ORDER BY price DESC, id
LIMIT 3;
```

| id | name | price |
|---|---|---|
| 7 | Weekend Crate | 21.00 |
| 5 | Grid Notebook | 7.00 |
| 4 | Rye Loaf | 5.50 |

`DESC` is for the column right before it alone. Here `price` goes down and `id` goes up.

## Each once

`DISTINCT` drops rows that repeat. It looks at the whole row you select, not at one column.

```sql example
SELECT DISTINCT status
FROM orders
ORDER BY status;
```

| status |
|---|
| cancelled |
| paid |
| refunded |

![DISTINCT city gives each city once; DISTINCT name, city still repeats Lisbon](visuals/sql-distinct-rows.json)

> **More detail.**
>
> - `DISTINCT` keeps one NULL: here it sees all NULLs as the same.
> - It works after `SELECT` and before `ORDER BY`, so you can only sort by columns that you select.
> - `DISTINCT` is no cure for a query that gives rows twice. When you did not expect repeated rows, find
>   out where they come from. It is mostly a [join](wiki:sql-double-counting).

## Skip some

`OFFSET 1` leaves out the first row, so `LIMIT 1 OFFSET 1` is the second one.

```sql example
SELECT DISTINCT hourly_wage
FROM staff
WHERE hourly_wage IS NOT NULL
ORDER BY hourly_wage DESC
LIMIT 1 OFFSET 1;
```

| hourly_wage |
|---|
| 18.00 |

If there is no second one, the result has **no row**. Put the query in brackets as a value,
`SELECT (…) AS wage`, and you get one row with NULL.

## Common mistakes

- **Forgetting where NULL sorts.** In PostgreSQL it comes last going up, and so **first** with `DESC`.
  Filter it out, or write `DESC NULLS LAST`.
- **`LIMIT` without `ORDER BY`**: three rows, but any three.
- **`LIMIT 1` for "the highest"** when several rows share it. If all of them are wanted, use a
  [ranking](wiki:sql-ranking).

> **More detail.**
>
> Other databases differ here. MySQL and SQL Server sort NULL first going up. SQL Server writes
> `SELECT TOP 3`, and the SQL standard `FETCH FIRST 3 ROWS ONLY`, which PostgreSQL knows too.
