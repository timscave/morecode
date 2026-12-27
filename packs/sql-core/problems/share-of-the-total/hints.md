## Hint 1

First the revenue of each product, one row for each. The windows come after that.

## Hint 2

`sum(revenue) OVER ()` with empty brackets is the sum of all the rows, written on each of them.

## Hint 3

The running sum needs the order of the answer in its window, with the id too. Otherwise two products with the same revenue are added at once.
