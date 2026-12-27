## Hint 1

Take it in steps: which rows can be sold, in what order, and how many of them.

## Hint 2

`ORDER BY` takes several columns. The second one only matters where the first one is equal.

## Hint 3

`LIMIT 3` keeps the first three rows, after the sorting. In PostgreSQL a NULL sorts after every number, but it can still end up in the first three.
