## Two steps with names

`WITH` gives a query a name, and what comes after can read it like a table. The second step is made from
the first, so the multiplication is written once.

```sql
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
JOIN category_revenue c ON c.category = p.category;
```

- The inner join with `order_items` leaves out what was never sold.
- Group by the product's **id**: two products of one category may have the same name.
- `revenue` is `numeric`, so the division keeps its decimals.

## With a window

`sum(…) OVER (PARTITION BY category)` gives the total of the category on every row, and the second step is
gone.

```sql
WITH product_revenue AS (
  SELECT p.id, p.category, p.name, sum(i.quantity * i.unit_price) AS revenue
  FROM products p
  JOIN order_items i ON i.product_id = p.id
  GROUP BY p.id
)
SELECT
  category,
  name,
  revenue,
  round(100 * revenue / sum(revenue) OVER (PARTITION BY category), 1) AS share
FROM product_revenue;
```
