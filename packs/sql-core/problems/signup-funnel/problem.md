A new learner takes four steps: they visit, they sign up, they run some code, they solve a problem. Where do we lose them?

In the table `events`, the `name` of the four steps is `visited`, `signed_up`, `first_run` and `first_solve`, in this order.
A learner has reached

- `visited` when they have such an event;
- each later step when they have such an event **at or after** the earliest moment they reached the step before it.

So somebody who ran code before they signed up has not reached `first_run`, unless they ran some again afterwards. Each step
can have several events for one learner.

Return one row with four columns named after the steps: `visited`, `signed_up`, `first_run` and `first_solve`, each with the
number of learners who reached it. With no events, all four are 0.
