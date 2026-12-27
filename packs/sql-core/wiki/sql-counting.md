+++
title = "Counting the right thing"
topics = ["Aggregation"]
order = 2
problems = ["solvers-per-problem", "average-basket", "solved-them-all"]
+++

`count(*)`, `count(column)` and `count(DISTINCT column)` count three different things. Before you write
one, say what a single unit of your answer is.

![The same five rows counted three ways: 5 rows, 4 values that are not NULL, 2 different values](visuals/sql-three-counts.json)

## Three counts

| | Counts |
|---|---|
| `count(*)` | rows |
| `count(status)` | rows where `status` is not NULL |
| `count(DISTINCT learner_id)` | different values, without NULL |

## The example in code

```sql example
SELECT
  problem_id,
  count(*) AS submissions,
  count(status) AS judged,
  count(DISTINCT learner_id) AS learners
FROM submissions
GROUP BY problem_id
ORDER BY problem_id;
```

| problem_id | submissions | judged | learners |
|---|---|---|---|
| 1 | 4 | 4 | 3 |
| 2 | 2 | 2 | 1 |
| 3 | 1 | 1 | 1 |
| 4 | 3 | 2 | 3 |

Problem 1 has four submissions by three learners. The last submission to problem 4 is still being judged.

## What is one row?

Say it before you count: "a row of `submissions` is one try". When the question is about learners and a
row is a try, you need `DISTINCT`.

The same goes for an average. In `order_items` a row is one product in one order, so `avg` gives the
average **row**. For the average order, divide by the number of orders:

```sql example
SELECT
  round(avg(quantity * unit_price), 2) AS per_row,
  round(sum(quantity * unit_price) / count(DISTINCT order_id), 2) AS per_order
FROM order_items;
```

| per_row | per_order |
|---|---|
| 5.36 | 8.03 |

> **More detail.**
>
> What one row stands for is called the **grain** of a table. It is the first thing to ask of any table
> you don't know, and [Data engineering](wiki:grain-and-star-schema) builds whole designs on it.
>
> `count(DISTINCT a, b)` is not PostgreSQL. Count pairs with `count(DISTINCT (a, b))`, in double brackets.

## Use it when

- "How many different", "how many people": `count(DISTINCT …)`.
- "All of them": compare the number of different things somebody has with the number there is.
- Something is missing in some rows, and you want to know in how many: `count(*) - count(column)`.

## Common mistakes

- **`count(status = 'accepted')`** counts every row where the test gives an answer, a false one as well.
  Use a [condition](wiki:sql-conditional-totals).
- **`sum(DISTINCT total)`** to repair a doubled sum. It also drops two real orders of the same amount. See
  [Double counting](wiki:sql-double-counting).
- **`count(1)`** is neither faster nor different: it is `count(*)`.
