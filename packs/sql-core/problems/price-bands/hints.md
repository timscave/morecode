## Hint 1

`CASE WHEN … THEN … ELSE … END` gives a value that depends on the row.

## Hint 2

The branches are tried from the top, and the first true one wins. So the second one does not have to repeat what the first has ruled out.

## Hint 3

A NULL price makes every comparison unknown, so it falls through to `ELSE`. Give it a branch of its own.
