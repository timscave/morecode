## Hint 1

`extract(isodow FROM …)` gives 1 for Monday to 7 for Sunday. With `dow`, Sunday is 0.

## Hint 2

Grouping the learners gives a row only for the days that occur. Start with a list of all seven.

## Hint 3

`generate_series(1, 7)` is that list. Join the learners to it, and count something that is NULL when there is no learner.
