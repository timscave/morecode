+++
title = "SQL basics"
topics = ["Basics"]
overview = "Ask one table a question"
problems = [
  "big-orders",
  "not-invited-by-learner-one",
  "cheapest-in-stock",
  "where-learners-live",
  "price-bands",
  "money-kept",
  "second-highest-wage",
]
+++

You say **what** you want, not how to find it. The database reads the tables, does the work, and gives
back a new table: the result.

## What does your problem ask?

- Which clause does what, and why a name is "not found": [How a query runs](wiki:sql-how-a-query-runs)
- Only some of the rows, or a value that is missing: [Filters and NULL](wiki:sql-filters-and-null)
- In an order, each once, or the first few: [Sorting, DISTINCT and LIMIT](wiki:sql-sorting-distinct-limit)
- A word or a number that depends on the row: [CASE](wiki:sql-case)

## The two sets of tables

Every lesson and problem uses the same tables. A problem shows the ones it needs, often with fewer
columns.

**The community**, where people practise coding problems:

- `learners`, with who invited them in `invited_by`, and `problems`, with the `minutes` they should take.
- `submissions`: a learner tries a problem. A `status` of NULL is still being judged.
- `study_sessions`, from `started_at` to `ended_at`, and `events`, what a learner did in the app.

**Semicolon, the café next door:**

- `customers`, `products`, and `orders` with their `order_items` and `payments`.
- `card_movements`, money put on a gift card and spent from it, and `bookings` of the café's rooms.
- `staff`, with their `manager_id`, and `product_parts`: what is in a box.

> **More detail.**
>
> - A column that ends in `_id` holds the `id` of a row in another table. `orders.customer_id` is 1 for
>   an order of customer 1, and NULL for somebody who paid at the counter and left no name.
> - The **primary key** is the column, or columns, that no two rows share. It is `id` nearly everywhere.
> - The database is PostgreSQL 19. Most of what you learn works in other databases too, and the lessons
>   say where it does not.

## The rows in the lessons

The examples run on a few rows, so that you can check a result by eye. These are the tables you will meet
most.

```sql example
SELECT * FROM learners ORDER BY id;
```

| id | name | email | city | invited_by | joined_on |
|---|---|---|---|---|---|
| 1 | Nour | nour@mail.test | Lisbon | NULL | 2026-01-05 |
| 2 | Ivo | ivo@post.test | Oslo | 1 | 2026-01-12 |
| 3 | Mei | NULL | Lisbon | 1 | 2026-02-02 |
| 4 | Lena | lena@mail.test | NULL | 2 | 2026-02-14 |
| 5 | Otis | otis@post.test | Turin | NULL | 2026-03-01 |
| 6 | Ines | ines@mail.test | Oslo | 4 | 2026-03-09 |

```sql example
SELECT * FROM problems ORDER BY id;
```

| id | title | topic | difficulty | minutes |
|---|---|---|---|---|
| 1 | Two Bowls | arrays | easy | 10 |
| 2 | Lost Keys | hashing | easy | 15 |
| 3 | Train Yard | graphs | hard | 45 |
| 4 | Night Shift | graphs | medium | 30 |
| 5 | Paper Maze | graphs | hard | NULL |

```sql example
SELECT * FROM submissions ORDER BY id;
```

| id | learner_id | problem_id | status | runtime_ms | submitted_at |
|---|---|---|---|---|---|
| 1 | 1 | 1 | accepted | 40 | 2026-03-02 09:00:00 |
| 2 | 1 | 2 | wrong answer | 55 | 2026-03-03 09:10:00 |
| 3 | 1 | 2 | accepted | 52 | 2026-03-03 09:20:00 |
| 4 | 1 | 3 | accepted | 210 | 2026-03-04 20:00:00 |
| 5 | 2 | 1 | wrong answer | 90 | 2026-03-02 18:00:00 |
| 6 | 2 | 1 | accepted | 61 | 2026-03-05 18:30:00 |
| 7 | 3 | 1 | accepted | 35 | 2026-03-03 12:00:00 |
| 8 | 3 | 4 | time limit | NULL | 2026-03-06 12:00:00 |
| 9 | 1 | 4 | accepted | 120 | 2026-03-07 08:00:00 |
| 10 | 2 | 4 | NULL | NULL | 2026-03-07 21:00:00 |

```sql example
SELECT * FROM products ORDER BY id;
```

| id | name | category | price | stock |
|---|---|---|---|---|
| 1 | Espresso | coffee | 2.20 | 100 |
| 2 | Flat White | coffee | 3.80 | 80 |
| 3 | Croissant | bakery | 2.50 | 12 |
| 4 | Rye Loaf | bakery | 5.50 | 0 |
| 5 | Grid Notebook | shop | 7.00 | 25 |
| 6 | Breakfast Box | boxes | NULL | 5 |
| 7 | Weekend Crate | boxes | 21.00 | 3 |

```sql example
SELECT * FROM orders ORDER BY id;
```

| id | customer_id | channel | status | total | refunded | ordered_at |
|---|---|---|---|---|---|---|
| 1 | 1 | counter | paid | 6.90 | NULL | 2026-03-02 08:15:00 |
| 2 | 2 | online | paid | 14.00 | NULL | 2026-03-02 10:00:00 |
| 3 | NULL | counter | paid | 3.80 | NULL | 2026-03-03 08:05:00 |
| 5 | 1 | online | refunded | 12.50 | 5.50 | 2026-03-03 19:00:00 |
| 6 | 3 | counter | cancelled | 2.20 | NULL | 2026-03-05 09:00:00 |
| 9 | 1 | counter | paid | 8.80 | NULL | 2026-03-06 08:20:00 |
