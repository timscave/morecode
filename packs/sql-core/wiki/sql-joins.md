+++
title = "Joins"
topics = ["Joins"]
overview = "Two tables side by side"
problems = [
  "orders-with-names",
  "customers-who-never-ordered",
  "paid-more-than-the-manager",
  "study-partners",
  "unsold-in-march",
  "revenue-per-category",
  "the-doubled-total",
  "bought-together",
]
+++

A table keeps one kind of thing. A join puts rows of two tables next to each other, so that one query can
use both.

## What does your problem ask?

- Columns of two tables in one row: [Inner and outer joins](wiki:sql-inner-and-outer-joins)
- What has no partner: never ordered, never solved: [Rows with no match](wiki:sql-rows-with-no-match)
- Two rows of the same table: a manager, a pair, a duplicate: [A table joined to itself](wiki:sql-self-joins)
- Totals over several tables, and they are too high: [Double counting](wiki:sql-double-counting)

## The example in code

```sql example
SELECT o.id, c.name, o.total
FROM orders o
JOIN customers c ON c.id = o.customer_id
ORDER BY o.id;
```

| id | name | total |
|---|---|---|
| 1 | Rosa | 6.90 |
| 2 | Bram | 14.00 |
| 5 | Rosa | 12.50 |
| 6 | Ilse | 2.20 |
| 9 | Rosa | 8.80 |

Think of it as every order next to every customer, of which only the pairs that pass the `ON` stay. The
order of nobody known, number 3, finds no customer and is gone.

## How many rows come out?

Ask this before you run any join. For each row on the left, count the partners it finds on the right.

- **At most one partner**: an order has one customer. The result has no more rows than `orders`.
- **Several partners**: a customer has many orders. Each customer comes back once for each of them.
- **No condition at all**: every pair. 1,000 rows and 1,000 rows make a million.

> **More detail.**
>
> - Give each table a short name and write it before every column. `id` alone is an error once two tables
>   have one.
> - `USING (order_id)` is short for `ON a.order_id = b.order_id`, when both columns have that name.
> - `FROM a, b WHERE a.id = b.a_id` is the old way to write an inner join. It works, and it is easy to
>   forget the condition.
> - How the database finds the partners quickly, with nested loops, hashes or sorted rows, is explained in
>   [Joins at scale](wiki:joins-at-scale).
