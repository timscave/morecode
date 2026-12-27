Most learners came because somebody invited them, who had been invited by somebody else, and so on.

`learners.invited_by` is the id of the person who sent the invitation, or NULL for somebody who came
without one. Follow the invitations back from every learner to the one who started the chain.

For each row of `learners`, return its `name`, `started_by`, the name of the learner at the start of the
chain, and `steps`, how many invitations lie between the two. Somebody who came without an invitation
started their own chain: they are their own `started_by`, with 0 steps. Order the rows by the id of the
learner.

No chain goes round in a circle.
