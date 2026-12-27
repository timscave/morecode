## Hint 1

First find how many problems each learner has solved. That is a `GROUP BY`.

## Hint 2

`rank() OVER (ORDER BY …)` numbers the rows of a result without grouping them. A window function may use an aggregate inside its `ORDER BY`.

## Hint 3

There are three functions that number rows. They differ in what they do with a tie.
