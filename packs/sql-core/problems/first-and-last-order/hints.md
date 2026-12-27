## Hint 1

`min(total)` is the smallest amount, not the first one. You need the amount of the row with the smallest time.

## Hint 2

`first_value(total) OVER (PARTITION BY … ORDER BY …)` reads it from the first row of the window.

## Hint 3

`last_value` with the same window gives you the current row. With an `ORDER BY`, the window ends there. You can turn the order round, or make the frame longer.
