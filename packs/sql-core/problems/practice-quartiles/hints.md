## Hint 1

One timestamp minus another is an interval, and intervals can be added up.

## Hint 2

`extract(epoch FROM …)` turns an interval into seconds.

## Hint 3

There is a window function that cuts the rows into `n` equal parts: `ntile(4)`.
