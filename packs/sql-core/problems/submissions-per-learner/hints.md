## Hint 1

You want one row for each learner, made from all of that learner's rows. That is what `GROUP BY` does.

## Hint 2

`count(*)` counts the rows of a group. `max(…)` of a timestamp is the latest one.

## Hint 3

`ORDER BY` can use the name you gave a column: `ORDER BY attempts DESC, …`.
