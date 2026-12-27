## Hint 1

The balance is the sum of all the movements of this card up to this one.

## Hint 2

`sum(amount) OVER (PARTITION BY … ORDER BY …)` adds up as it goes.

## Hint 3

Look at two movements at the same moment. Do both show the balance after the second one? Then the order in your window has a tie.
