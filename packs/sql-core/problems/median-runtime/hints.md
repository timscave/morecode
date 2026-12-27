## Hint 1

Line up the values of each problem and number them. Which numbers are in the middle, for 5 values and for 6?

## Hint 2

With `n` values these are the numbers `(n + 1) / 2` and `(n + 2) / 2`, in whole numbers. For an odd `n` they are the same.

## Hint 3

PostgreSQL has an aggregate for it: `percentile_cont(0.5) WITHIN GROUP (ORDER BY …)`.
