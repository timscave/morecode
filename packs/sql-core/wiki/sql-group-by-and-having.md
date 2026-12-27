+++
title = "GROUP BY and HAVING"
topics = ["Aggregation"]
order = 1
problems = ["submissions-per-learner", "often-solved-problems", "solved-them-all"]
+++

`GROUP BY` puts the rows with the same value together. Each group becomes one row of the result.

![Six orders form a group for each channel, each group becomes one row, and HAVING drops the smaller one](visuals/sql-groups.json)

## The word "each"

"How many orders for **each** channel" is `GROUP BY channel`. What comes after "each" is what you group
by, and what comes before it is the aggregate.

Group by two columns, and there is a group for each pair of values that occurs.

## The example in code

```sql example
SELECT channel, count(*) AS orders, sum(total) AS money
FROM orders
GROUP BY channel
ORDER BY channel;
```

| channel | orders | money |
|---|---|---|
| counter | 4 | 21.70 |
| online | 2 | 26.50 |

## WHERE for rows, HAVING for groups

![A test on one row goes into WHERE, before the grouping; a test on a whole group goes into HAVING, after it](visuals/sql-where-having.json)

`WHERE` runs before there are groups, so it can't ask how large one is. `HAVING` runs after, and sees
each group as a whole.

```sql example
SELECT customer_id, count(*) AS orders
FROM orders
WHERE status <> 'cancelled' AND customer_id IS NOT NULL
GROUP BY customer_id
HAVING count(*) >= 2
ORDER BY customer_id;
```

| customer_id | orders |
|---|---|
| 1 | 3 |

> **More detail.**
>
> - `HAVING` comes before `SELECT`, so it does not know the name `orders`: repeat `count(*)`. MySQL and
>   SQLite let you use the name there, and PostgreSQL does not.
> - A condition on single rows belongs in `WHERE` even where both would work. The database then has fewer
>   rows to group.
> - All NULLs form one group. The orders of nobody known would be one line of the result here.

## What SELECT may name

Only what you group by, and aggregates. Any other column has several values in a group, and PostgreSQL
won't choose one for you:

```sql fragment
SELECT channel, status, count(*)
FROM orders
GROUP BY channel;
-- ERROR: column "orders.status" must appear in the GROUP BY clause or be used in an aggregate function
```

> **More detail.**
>
> There is one exception. When you group by the primary key, the other columns of that table are allowed,
> because each group then has one row of it. `GROUP BY customers.id` lets you select `customers.name`.

## Common mistakes

- **Grouping by too much.** With `GROUP BY channel, status` you get a row for each pair, not for each
  channel.
- **Grouping by a name.** Two customers are called Rosa. Group by the `id`, and show the name.
- **Expecting a group with nothing in it.** A channel with no order has no rows, and so no group. To get a
  0 for it, start from a table that has it and [join](wiki:sql-rows-with-no-match).
