## Hint 1

Two kinds of rows are worked out in two ways. That is a `CASE`.

## Hint 2

Try `total - refunded` on an order with no refund. What does taking away NULL give?

## Hint 3

`COALESCE(a, b)` gives the first of its values that is not NULL.
