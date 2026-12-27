+++
title = "Inner and outer joins"
topics = ["Joins"]
order = 1
problems = ["orders-with-names", "revenue-per-category"]
+++

What should happen to a row that finds no partner? An inner join drops it. An outer join keeps it, with
NULL where the partner would be.

![Four orders look for their customer: an inner join drops the order without one, a left join keeps it with NULL](visuals/sql-inner-left.json)

## Which rows survive

| Join | Keeps the rows without a partner of |
|---|---|
| `JOIN` | neither table |
| `LEFT JOIN` | the first table |
| `RIGHT JOIN` | the second table |
| `FULL JOIN` | both |

`LEFT JOIN` is nearly always the one you want of the last three. Put the table whose rows must all be in
the answer first.

## The example in code

```sql example
SELECT o.id, COALESCE(c.name, 'Walk-in') AS customer, o.total
FROM orders o
LEFT JOIN customers c ON c.id = o.customer_id
ORDER BY o.id;
```

| id | customer | total |
|---|---|---|
| 1 | Rosa | 6.90 |
| 2 | Bram | 14.00 |
| 3 | Walk-in | 3.80 |
| 5 | Rosa | 12.50 |
| 6 | Ilse | 2.20 |
| 9 | Rosa | 8.80 |

## ON is not WHERE

![A test on the right table in WHERE throws away the customers that LEFT JOIN had kept; in ON it does not](visuals/sql-on-where.json)

`ON` decides who is a partner. `WHERE` looks at the finished rows, and there a customer without an order
has a `status` of NULL. So `WHERE o.status = 'paid'` drops them again.

```sql example
SELECT c.id, c.name, o.id AS paid_order
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id AND o.status = 'paid'
ORDER BY c.id, o.id;
```

| id | name | paid_order |
|---|---|---|
| 1 | Rosa | 1 |
| 1 | Rosa | 9 |
| 2 | Bram | 2 |
| 3 | Ilse | NULL |
| 4 | Dario | NULL |
| 5 | Rosa | NULL |

A condition on the **first** table belongs in `WHERE`. In the `ON` of a left join it drops nothing: the
row just finds no partner.

## Chains of joins

Once you have a `LEFT JOIN`, the joins that follow it mostly have to be left joins too. An inner join on a
column of the second table drops the rows with NULL in it.

> **More detail.**
>
> When all the later tables should count as one, join them first, in a query in brackets:
> `products p LEFT JOIN (SELECT … FROM order_items i JOIN orders o ON …) s ON s.product_id = p.id`.
> Inside, inner joins drop what does not matter. Outside, every product stays.

## Common mistakes

- **An inner join by habit.** Rows disappear, and no message says so. Compare the number of rows before
  and after.
- **`count(*)` after a left join**: a customer without orders still has one row, and counts as 1. Count a
  column of the second table, `count(o.id)`.
- **Joining on the wrong id.** `c.id = o.id` gives a result too, just a senseless one.
