A single day says little about a café: Mondays are quiet and Saturdays are not. The average of a week says
more.

For each day with at least one row in `orders` with the status `paid`, return the `day`, the `revenue` of
that day, which is the sum of `total` over its paid orders, and `week_average`: the revenue of the seven
days that end with this one, divided by 7 and rounded to 2 decimals.

A day without a paid order had a revenue of 0. It has no row in the answer, but it is one of the seven days
all the same. So are the days before the café had its first order. Order the rows by `day`.
