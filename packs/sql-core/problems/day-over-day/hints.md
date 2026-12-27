## Hint 1

First count the submissions of each day.

## Hint 2

`lag(submissions) OVER (ORDER BY day)` gives the number from the row before. That row need not be the day before.

## Hint 3

`lag(day)` tells you which day that row is. In PostgreSQL, `day - 1` is the day before a date.
