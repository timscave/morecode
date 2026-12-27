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

The new column `doubled` is worked out for each row that `WHERE` kept. `AS` gives it a name, and the
problems check that name.

## What a step can see

A step knows only the names that exist by then. `ORDER BY` comes after `SELECT`, so it can use `doubled`.
`WHERE` comes before it, so it can't:

```sql fragment
SELECT id, total * 2 AS doubled
FROM orders
WHERE doubled > 20;   -- ERROR: column "doubled" does not exist
```

Write the sum again, `WHERE total * 2 > 20`, or put the first query in the `FROM` of a second one
([Subqueries](wiki:sql-subqueries)).

## A table has no order

![The same query twice, with the rows in two orders, beside ORDER BY id with one](visuals/sql-no-order.json)

The rows of a table are a heap, not a list. Without `ORDER BY` the database gives them as it finds them,
and that can change from one run to the next.

- A problem that asks for an order says so. Then every tie has to be decided too.
- Any other problem takes your rows in any order.

## Common mistakes

- **Double quotes around text.** `'paid'` is a text, `"paid"` is the name of a column.
- **`SELECT *`** when the problem names its columns: one too many is a wrong answer.
- **`==`** for equal. In SQL it is one `=`, and "different" is `<>` (or `!=`).
- **A comma after the last column**, right before `FROM`: a syntax error.

> **More detail.**
>
> Capitals don't matter outside quotes: `select`, `SELECT` and `Select` are one word, and so are `Orders`
> and `orders`. In quotes they do: `'Paid'` is not `'paid'`.
>
> A comment starts with `--` and goes to the end of the line. The `;` at the end closes the statement.
