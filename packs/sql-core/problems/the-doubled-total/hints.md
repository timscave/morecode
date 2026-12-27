## Hint 1

Join all three tables and look at one order with 2 items and 2 payments. How many rows does it have?

## Hint 2

Each item meets each payment, so both sums count too much. `DISTINCT` can't repair it, as two real payments may be equal.

## Hint 3

Add up the items in one query and the payments in another, each with one row for each order. Then join the two results.
