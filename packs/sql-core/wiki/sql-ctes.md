+++
title = "CTEs"
topics = ["Subqueries and CTEs"]
order = 2
problems = ["share-of-the-category", "above-average-spenders"]
+++

`WITH` gives a query a name. What follows can read it like a table. Its full name is common table
expression, CTE for short.

![Three steps with names: the amounts of items become a revenue for each product, then for each category, then a share](visuals/sql-cte-steps.json)

## Steps you can read

Subqueries are read from the inside out. CTEs are read from top to bottom, and each step can use all the
steps above it.

```sql example
WITH product_revenue AS (
  SELECT p.id, p.category, p.name, sum(i.quantity * i.unit_price) AS revenue
  FROM products p
  JOIN order_items i ON i.product_id = p.id
  GROUP BY p.id
),
category_revenue AS (
  SELECT category, sum(revenue) AS revenue
  FROM product_revenue
  GROUP BY category
)
SELECT p.category, p.name, p.revenue, round(100 * p.revenue / c.revenue, 1) AS share
FROM product_revenue p
JOIN category_revenue c ON c.category = p.category
ORDER BY p.category, p.revenue DESC;
```

| category | name | revenue | share |
|---|---|---|---|
| bakery | Croissant | 7.50 | 57.7 |
| bakery | Rye Loaf | 5.50 | 42.3 |
| coffee | Flat White | 7.60 | 53.5 |
| coffee | Espresso | 6.60 | 46.5 |
| shop | Grid Notebook | 21.00 | 100.0 |

`WITH` stands once, a comma goes between the steps, and there is none before the last query.

## One result, used twice

Here `product_revenue` is read by the second step and by the last one. As subqueries, you would write the
same query twice and one day change only one of them.

## Use it when

- The answer takes two steps or more, such as a sum for each product and then for each category.
- A step has a name that explains it: `spending`, `first_orders`, `days`.
- You can't use a new column in the same query: name it in one step, and filter on it in the next.

> **More detail.**
>
> - **It is no copy on disk.** A CTE lives as long as the query. For something that stays, there are views
>   and tables.
> - **Speed.** PostgreSQL treats a CTE that is used once as if you had written it in place. One that is used
>   more often is worked out once and kept. `AS MATERIALIZED` and `AS NOT MATERIALIZED` say which you want.
> - A name may be that of a real table. The CTE then hides it, which is a good way to confuse a reader.

## Common mistakes

- **A comma after the last step**, or `WITH` before each one: both are syntax errors.
- **`ORDER BY` inside a step.** The order is not passed on. Sort in the last query.
- **A step for everything.** Three lines that filter one table need no name of their own.
