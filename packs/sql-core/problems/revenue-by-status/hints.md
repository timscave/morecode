## Hint 1

`GROUP BY channel, status` gives the right numbers, but one below the other. You want one row for each channel.

## Hint 2

So group by the channel alone, and let each of three sums look at a part of the rows.

## Hint 3

`sum(total) FILTER (WHERE status = 'paid')` adds up some rows of the group. When there are none, it gives NULL.
