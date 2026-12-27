## Hint 1

You need a numbering that starts again for each role: `PARTITION BY role`.

## Hint 2

"The three highest different wages" means that two people with the same wage take up one place, and the next wage is the next place.

## Hint 3

A window function can't stand in `WHERE`. Number the rows in one query, and filter in the query around it.
