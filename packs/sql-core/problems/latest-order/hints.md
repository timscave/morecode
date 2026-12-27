## Hint 1

`max(ordered_at)` gives the time, but you need the total of that same row.

## Hint 2

"The latest" means that no other order of this customer comes after it. Sorting one customer's orders and taking the first does it too.

## Hint 3

`(ordered_at, id)` can be compared as a pair: first the time, then the id where the times are equal.
