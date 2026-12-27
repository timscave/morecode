## Hint 1

You don't need the missing numbers one by one. You need the places where the ids jump.

## Hint 2

`lead(id) OVER (ORDER BY id)` puts the next id next to each one.

## Hint 3

When the next id is not `id + 1`, the gap begins right after this one and ends right before the next.
