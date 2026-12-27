## Hint 1

The days you look for are in no table. You have to make them.

## Hint 2

`generate_series(from, to, INTERVAL '1 day')` gives a row for each day.

## Hint 3

Then keep the days that find no sale: `NOT EXISTS`, or a `LEFT JOIN` with `IS NULL`.
