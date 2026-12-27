Look at each `role` in the table `staff` by itself, and at the three highest **different** wages in it.

Return the `role`, the `name` and the `hourly_wage` of everybody who earns one of those. If a role has
fewer than three different wages, everybody in it with a wage is in the answer.

People with the same wage are all in or all out, so a role can have more than three rows. An `hourly_wage`
of NULL is not agreed yet, and is no wage.
