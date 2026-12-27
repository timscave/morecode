## Hint 1

Sort the wages from high to low. Which rows are in the way of the second one?

## Hint 2

`DISTINCT` leaves each wage once. `OFFSET 1` skips the first row.

## Hint 3

A query with no rows to give returns no row, not a NULL. A query in brackets used as a **value**, `SELECT (SELECT …)`, gives NULL then.
