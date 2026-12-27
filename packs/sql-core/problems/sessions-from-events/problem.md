The app writes down what learners do, but not when a visit begins or ends. Find the visits.

A row of `events` is something a learner did, at `happened_at`. The events of a learner belong to one session as long as
no pause between two of them that follow each other is longer than 30 minutes. A pause of exactly 30 minutes does not
end a session. A longer one does, and the next event begins a new session.

Return a row for each session of each learner: the `learner_id`, `session`, its number for this learner (1 is the
first), `started_at` and `ended_at`, the times of its first and last event, and `events`, how many it has. Order the
rows by `learner_id`, then by `session`.
