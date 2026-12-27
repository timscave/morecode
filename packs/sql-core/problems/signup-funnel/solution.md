## One query for each step

Each step keeps, for each learner, the earliest moment they reached it. The next one joins that moment and looks for events
from then on.

```sql
WITH visit AS (
  SELECT learner_id, min(happened_at) AS reached_at
  FROM events
  WHERE name = 'visited'
  GROUP BY learner_id
),
signup AS (
  SELECT e.learner_id, min(e.happened_at) AS reached_at
  FROM visit v
  JOIN events e ON e.learner_id = v.learner_id AND e.happened_at >= v.reached_at
  WHERE e.name = 'signed_up'
  GROUP BY e.learner_id
),
run AS (
  SELECT e.learner_id, min(e.happened_at) AS reached_at
  FROM signup s
  JOIN events e ON e.learner_id = s.learner_id AND e.happened_at >= s.reached_at
  WHERE e.name = 'first_run'
  GROUP BY e.learner_id
),
solve AS (
  SELECT e.learner_id, min(e.happened_at) AS reached_at
  FROM run r
  JOIN events e ON e.learner_id = r.learner_id AND e.happened_at >= r.reached_at
  WHERE e.name = 'first_solve'
  GROUP BY e.learner_id
)
SELECT
  (SELECT count(*) FROM visit) AS visited,
  (SELECT count(*) FROM signup) AS signed_up,
  (SELECT count(*) FROM run) AS first_run,
  (SELECT count(*) FROM solve) AS first_solve;
```

**Why the earliest moment is enough.** The sooner a step is reached, the more events lie after it. If somebody can reach the
next step at all, they can reach it from the earliest moment of this one.

**The usual shortcut** counts the learners with each kind of event:
`count(DISTINCT learner_id) FILTER (WHERE name = 'signed_up')`. It ignores the order, and a later step can then have more people
than an earlier one. Comparing only `min(…)` of each kind goes wrong as well: a run before the signup hides the one after it.
