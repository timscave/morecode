+++
title = "Sorting, DISTINCT and LIMIT"
topics = ["Basics"]
order = 3
problems = ["cheapest-in-stock", "where-learners-live", "second-highest-wage"]
+++

"The three cheapest" is two steps: put the rows in order, then keep the first three.

![Products sorted by price and then by id, with the first three kept](visuals/sql-sort-and-cut.json)

## Break every tie

Two rows with the same price may come in either order. When `LIMIT` cuts between them, chance decides which
one you get.

Add columns until no two rows are equal. The primary key always does it: `ORDER BY price, id`.

## The example in code

```sql example
SELECT id, name, price
FROM products
WHERE price IS NOT NULL
ORDER BY price DESC, id
LIMIT 3;
```

| id | name | price |
|---|---|---|
| 7 | Weekend Crate | 21.00 |
| 5 | Grid Notebook | 7.00 |
| 4 | Rye Loaf | 5.50 |
