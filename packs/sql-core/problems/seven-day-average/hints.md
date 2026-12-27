## Hint 1

First make one row for each day. `ordered_at::date` is the day of a timestamp.

## Hint 2

A window can move along with the current row. `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW` is seven **rows**. Are those always seven days?

## Hint 3

`RANGE BETWEEN INTERVAL '6 days' PRECEDING AND CURRENT ROW` looks at the value of the day, not at the number of rows.
