## Hint 1

Clean the addresses first: `lower(…)` for the capitals, `trim(…)` for the spaces.

## Hint 2

You need two things for each row: its own id, and the smallest id with the same address. `min(id) OVER (PARTITION BY …)` puts the second one next to the first.

## Hint 3

A window takes all NULLs as one group. Leave them out before.
