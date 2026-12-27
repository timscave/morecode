+++
title = "Double counting"
topics = ["Joins"]
order = 4
problems = ["revenue-per-category", "the-doubled-total"]
+++

A join repeats a row for each partner it finds. A sum after the join counts the repeated row each time.

![Order 9 has two items and two payments: joined, that is four rows, and both sums are doubled](visuals/sql-fan-out.json)

## Where it comes from

An order has several items, and it has several payments. The two have nothing to do with each other, so
the join puts every item next to every payment.

```sql example
SELECT o.id, sum(i.quantity * i.unit_price) AS billed, sum(p.amount) AS paid
FROM orders o
JOIN order_items i ON i.order_id = o.id
JOIN payments p ON p.order_id = o.id
GROUP BY o.id
ORDER BY o.id;
```

| id | billed | paid |
|---|---|---|
| 1 | 6.90 | 13.80 |
| 2 | 14.00 | 14.00 |
| 3 | 3.80 | 3.80 |
| 5 | 12.50 | 25.00 |
| 9 | 17.60 | 17.60 |

Order 9 was 8.80, and here both sides say 17.60. For order 5, only `paid` is wrong: it has two items and
one payment.

## Add up first, then join

Bring each side down to **one row for an order** before they meet. Then nothing can be repeated.

```sql example
SELECT o.id, i.billed, p.paid
FROM orders o
JOIN (
  SELECT order_id, sum(quantity * unit_price) AS billed
  FROM order_items
  GROUP BY order_id
) i ON i.order_id = o.id
JOIN (
  SELECT order_id, sum(amount) AS paid
  FROM payments
  GROUP BY order_id
) p ON p.order_id = o.id
ORDER BY o.id;
```

| id | billed | paid |
|---|---|---|
| 1 | 6.90 | 6.90 |
| 2 | 14.00 | 14.00 |
| 3 | 3.80 | 3.80 |
| 5 | 12.50 | 12.50 |
| 9 | 8.80 | 8.80 |

If an order may have no payment, make these left joins, with `COALESCE(p.paid, 0)`.

## How to notice it

- **Count the rows** before and after a join. If you want one row for each order, the number must not grow.
- **Say what one row is** after each join: "an item of an order", then "an item of an order with one of its
  payments". The second one is no thing in the real world, and that is the warning.
- A single one-to-many join is fine, as long as you add up columns of the **many** side only.

> **More detail.**
>
> The columns of the "one" side go wrong even with one join. After `orders JOIN order_items`,
> `sum(o.total)` counts the total of an order once for each of its items.
>
> The effect is called a **fan-out**. In a warehouse it is why each fact table has a clear
> [grain](wiki:grain-and-star-schema).

## Common mistakes

- **`sum(DISTINCT amount)`** repairs the example and breaks the next one: two friends who pay 7.00 each have
  paid 14.00, not 7.00.
- **`SELECT DISTINCT`** over the whole query. It runs after the sums, and they are wrong by then.
- **Dividing by the number of partners.** It works until an order has none.
