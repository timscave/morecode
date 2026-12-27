Return one row with one column, `wage`: the second highest `hourly_wage` in the table `staff`.

Several people may earn the same. If two of them share the highest wage, the second highest is the next
**different** one below it. If there is no second one, `wage` is NULL, but the row is still there.

An `hourly_wage` that is NULL has not been agreed yet, and does not count as a wage.
