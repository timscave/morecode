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
