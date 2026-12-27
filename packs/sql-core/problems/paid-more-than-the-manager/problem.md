Every row of `staff` has the id of a manager in `manager_id`, who is a row of the same table. It is NULL
for somebody without one.

Return the people who earn more in an hour than their own manager: their name as `name`, and the name of
the manager as `manager`.

An `hourly_wage` of NULL is not agreed yet, so it can't be compared: that person is not in the answer, and
neither are the people they manage. Two people may have the same name, and each has a row.
