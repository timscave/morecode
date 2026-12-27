## Hint 1

Start with `invited_by <> 1` and look at who is missing from the result.

## Hint 2

Comparing NULL with anything, even with `<>`, gives neither true nor false. `WHERE` keeps only what is true.

## Hint 3

`IS NULL` is the test for NULL. Join it to the first one with `OR`.
