## Hint 1

Every moment of a month has to become the same value, so that you can group by it.

## Hint 2

`extract(month FROM ordered_at)` gives 3 for each March of every year. What gives the year as well?

## Hint 3

`date_trunc('month', ordered_at)` cuts a timestamp down to the start of its month.
