The app shows a flame for every day in a row on which somebody solved a problem. How long has it burned at most?

A learner has a **solving day** when they have at least one row in `submissions` on that date with the status
`accepted`. A streak is a run of solving days that follow each other in the calendar without a gap.

For each learner with at least one solving day, return the `learner_id` and `longest_streak`, the number of days in
their longest streak. A single day is a streak of 1. Several solved problems on one day are still one day.
