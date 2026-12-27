## Hint 1

Find the products that **were** sold in March first. Then the question is which ones are not among them.

## Hint 2

With `LEFT JOIN … WHERE orders.status = 'paid'`, the products without an order are thrown out again. Why?

## Hint 3

A month is `ordered_at >= '2026-03-01' AND ordered_at < '2026-04-01'`.
