## Hint 1

A percentage is a part divided by the whole, times 100. Both are counts of a group.

## Hint 2

Dividing two integers in PostgreSQL gives an integer: `2 / 3` is 0. Make one of them a decimal number, as `100.0 * 2 / 3`.

## Hint 3

`count(status)` skips the rows where the status is NULL.
