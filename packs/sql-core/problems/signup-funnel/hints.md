## Hint 1

Work out **when** each learner reached each step, one step at a time.

## Hint 2

The moment of the first step is the earliest `visited`. The moment of the second is the earliest `signed_up` that is not before it, and so on.

## Hint 3

A learner who did not reach a step has no row in it, so they can't reach the next one either. At the end, count the rows of each step.
