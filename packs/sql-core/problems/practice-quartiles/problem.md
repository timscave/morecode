The community wants to thank the quarter of its learners who practise the most.

A row of `study_sessions` lasts from `started_at` to `ended_at`. An `ended_at` of NULL means that the session
is still going on: leave that row out. For each learner with at least one finished session, return the
`learner_id`, the total `minutes` of their finished sessions, and their `quartile`.

Line the learners up by `minutes`, the most first, and those with equally many by their id. Cut that line into
4 parts, as equal as possible. The first part is quartile 1. If the learners can't be shared out evenly, the
first parts get one more each. Order the rows in the order of that line.
