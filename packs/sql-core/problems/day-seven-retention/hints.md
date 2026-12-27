## Hint 1

The two numbers come from two tables, and everybody has to count in the first one. So start with `learners` and use a `LEFT JOIN`.

## Hint 2

The condition on the day belongs in the `ON`. In PostgreSQL, a date plus 7 is the date a week later.

## Hint 3

Somebody who submits five times on that day has five rows after the join. What do you have to count?
