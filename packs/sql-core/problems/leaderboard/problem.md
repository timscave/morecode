Who has solved the most problems?

For each row of `learners` who has solved at least one problem, return their `place`, their `name`, and
`solved`: how many **different** problems they have a row for in `submissions` with the status `accepted`.

The most solved is place 1. Learners with equally many share a place, and the places after them are skipped:
two learners on place 1 are followed by place 3. Order the rows by `place`, then by the id of the learner.
