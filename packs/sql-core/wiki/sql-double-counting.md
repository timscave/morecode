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
