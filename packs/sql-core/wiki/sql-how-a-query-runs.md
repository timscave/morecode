+++
title = "How a query runs"
topics = ["Basics"]
order = 1
problems = ["big-orders"]
+++

A query is written in one order and worked out in another. Once you know the second one, most error
messages explain themselves.

![A query on four orders: FROM takes the rows, WHERE drops two, SELECT works out a column, ORDER BY sorts](visuals/sql-clauses.json)

## Written first, worked out late

`SELECT` is the first word you write and nearly the last thing that happens. Each step gets the rows the
step before it left.

1. `FROM` takes the rows of the table.
2. `WHERE` keeps those that pass a test.
3. `GROUP BY` and `HAVING` make groups, and keep some of them ([later](wiki:sql-group-by-and-having)).
4. `SELECT` works out the columns.
5. `ORDER BY` sorts, and `LIMIT` cuts.

> **More detail.**
>
> This is the order that decides what a query **means**. PostgreSQL may do the work in another one when
> that is faster, for example by reading an [index](wiki:database-indexing), but the result is always
> the one these steps give.

## The example in code

```sql example
SELECT id, total * 2 AS doubled
FROM orders
WHERE status = 'paid'
ORDER BY doubled DESC;
```

| id | doubled |
|---|---|
| 2 | 28.00 |
| 9 | 17.60 |
| 1 | 13.80 |
| 3 | 7.60 |
