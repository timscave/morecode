+++
title = "Sessions and funnels"
topics = ["Interview patterns"]
order = 2
problems = ["overlapping-bookings", "sessions-from-events", "signup-funnel", "peak-learners-online"]
+++

An app writes down **events**: who did what, and when. From them you make sessions, steps, and how many people were there at once.

## Sessions: mark the starts, add them up

A new session begins when the pause since the last event is too long, here more than 30 minutes.

![Each event gets a 1 when it starts a session and a 0 when not, and the running total numbers the sessions](visuals/sql-session-marks.json)

```sql example
WITH marked AS (
  SELECT
    learner_id,
    happened_at,
    CASE
      WHEN happened_at - lag(happened_at) OVER (PARTITION BY learner_id ORDER BY happened_at)
        <= INTERVAL '30 minutes'
      THEN 0
      ELSE 1
    END AS starts
  FROM events
)
SELECT
  learner_id,
  happened_at,
  starts,
  sum(starts) OVER (PARTITION BY learner_id ORDER BY happened_at) AS session
FROM marked
ORDER BY learner_id, happened_at;
```

| learner_id | happened_at | starts | session |
|---|---|---|---|
| 1 | 2026-03-02 10:00:00 | 1 | 1 |
| 1 | 2026-03-02 10:05:00 | 0 | 1 |
| 1 | 2026-03-02 10:20:00 | 0 | 1 |
| 1 | 2026-03-02 11:30:00 | 1 | 2 |
| 2 | 2026-03-02 10:02:00 | 1 | 1 |
| 2 | 2026-03-02 10:40:00 | 1 | 2 |
| 3 | 2026-03-02 10:10:00 | 1 | 1 |
| 3 | 2026-03-02 10:12:00 | 0 | 1 |
| 4 | 2026-03-02 12:00:00 | 1 | 1 |

The first event of a learner has nothing before it. Its comparison is unknown, so `ELSE` marks it as a start. Then group by
`learner_id, session` for the beginning, the end and the number of events.

## Funnels: one step after the other

A funnel counts how many people reach each step. Keep the moment at which each one reached a step, and look for the next event **from
then on**.

```sql example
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
)
SELECT
  (SELECT count(*) FROM visit) AS visited,
  (SELECT count(*) FROM signup) AS signed_up;
```

| visited | signed_up |
|---|---|
| 4 | 2 |

Each further step is one more `WITH` of the same form. Counting each kind of event on its own is shorter, but it also counts people who skipped a
step.

## Overlaps: each starts before the other ends

```sql example
SELECT a.room, a.id AS one, b.id AS other
FROM bookings a
JOIN bookings b ON b.room = a.room AND a.id < b.id
WHERE a.starts_at < b.ends_at AND b.starts_at < a.ends_at
ORDER BY one, other;
```

| room | one | other |
|---|---|---|
| Loft | 1 | 2 |

This one condition covers every way to overlap, also one inside the other. With `<`, two that only touch don't overlap.

## The most at once: add up the changes

Each start is +1 and each end is −1. In order of time, the running total is how many are there.

![Starts and ends of sessions in order of time, and the running total of learners online](visuals/sql-online.json)

```sql example
WITH changes AS (
  SELECT started_at AS moment, 1 AS change
  FROM study_sessions
  UNION ALL
  SELECT ended_at, -1
  FROM study_sessions
  WHERE ended_at IS NOT NULL
)
SELECT moment, sum(change) AS change, sum(sum(change)) OVER (ORDER BY moment) AS online
FROM changes
GROUP BY moment
ORDER BY moment;
```

| moment | change | online |
|---|---|---|
| 2026-03-02 08:50:00 | 1 | 1 |
| 2026-03-02 09:10:00 | 1 | 2 |
| 2026-03-02 09:20:00 | 1 | 3 |
| 2026-03-02 09:30:00 | -1 | 2 |
| 2026-03-02 09:40:00 | 0 | 2 |
| 2026-03-02 10:00:00 | -1 | 1 |
| 2026-03-02 10:10:00 | -1 | 0 |
| 2026-03-03 18:00:00 | 1 | 1 |

`GROUP BY moment` first adds up what happens at the same time. `sum(sum(change))` looks odd: the inner one is the sum of the group, and
the outer one is the window over the groups.

> **More detail.**
>
> - A funnel often has a time limit, such as "within 7 days of the visit". It goes into the join:
>   `AND e.happened_at < v.reached_at + INTERVAL '7 days'`. The earliest visit is then no longer always the best one.
> - PostgreSQL can forbid overlaps: an `EXCLUDE` constraint on the room and the range of time refuses the second booking.

## Common mistakes

- **`PARTITION BY` forgotten.** The events of two learners are then one session.
- **`UNION` in place of `UNION ALL`.** Two people who start at the same moment become one.
- **The edge not asked for.** Does a pause of exactly 30 minutes end a session? Is somebody still there at the moment they leave?
