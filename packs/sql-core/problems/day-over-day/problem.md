Is the community busier than yesterday?

For each day with at least one row in `submissions`, return the `day`, the number of `submissions` on it,
and `change`: that number minus the number of the day before.

"The day before" is the day before in the calendar. If nobody submitted anything on it, `change` is NULL,
because there is nothing to compare with. The first day has a `change` of NULL too. Order the rows by `day`.
