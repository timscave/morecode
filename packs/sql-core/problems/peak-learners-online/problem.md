How many people does the server have to carry at once?

A row of `study_sessions` means that a learner was online from `started_at` until `ended_at`. At the moment of `ended_at` they
are gone: when one session ends and another starts at the same moment, only the second one counts then. An `ended_at` of NULL
means that the session is still going on.

Return one row with `peak`, the largest number of sessions that were online at the same time, and `reached_at`, the
**first** moment with that many.

With no sessions, the answer has no rows. Every session that has ended did so after it started.
