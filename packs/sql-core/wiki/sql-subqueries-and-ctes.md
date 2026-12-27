+++
title = "Subqueries and CTEs"
topics = ["Subqueries and CTEs"]
overview = "Questions built from smaller ones"
problems = [
  "longer-than-its-topic",
  "latest-order",
  "share-of-the-category",
  "above-average-spenders",
  "invitation-chain",
  "what-is-in-the-box",
]
+++

The result of a query is a table, and a query reads tables. So one query can work on the result of
another.

## What does your problem ask?

- Compare each row with a total, an average or the latest one: [Subqueries](wiki:sql-subqueries)
- Several steps, or one result that is used twice: [CTEs](wiki:sql-ctes)
- Follow a chain or a tree of unknown depth: [Recursive CTEs](wiki:sql-recursive-ctes)

## Say it as steps

"Customers who spent more than the average customer" hides two questions. How much did each one spend? What
is the average of that? Write the steps down in words first, and give each its own query.

## The example in code

```sql example
WITH spending AS (
  SELECT customer_id, sum(total) AS spent
  FROM orders
  WHERE status <> 'cancelled' AND customer_id IS NOT NULL
  GROUP BY customer_id
)
SELECT customer_id, spent
FROM spending
WHERE spent > (SELECT avg(spent) FROM spending)
ORDER BY customer_id;
```

| customer_id | spent |
|---|---|
| 1 | 28.20 |

Two customers bought something. They spent 28.20 and 14.00, so 21.10 on average.

> **More detail.**
>
> - Run each step by itself while you write: replace the last query with `SELECT * FROM spending`.
> - An aggregate of an aggregate, `avg(sum(total))`, is an error. It always takes two steps.
