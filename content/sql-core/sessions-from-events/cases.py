"""Pauses of exactly 30 minutes, sessions longer than that, sessions over midnight, and equal times."""

from datetime import timedelta

import world

EXAMPLES = [
    {
        "events": [
            [1, 1, "visited", "2026-03-02 10:00:00"],
            [2, 1, "signed_up", "2026-03-02 10:05:00"],
            [3, 2, "visited", "2026-03-02 10:02:00"],
            [4, 1, "first_run", "2026-03-02 10:35:00"],
            [5, 1, "visited", "2026-03-02 11:30:00"],
            [6, 2, "signed_up", "2026-03-02 10:40:00"],
        ]
    },
    {
        "events": [
            [1, 7, "visited", "2026-03-02 23:50:00"],
            [2, 7, "first_run", "2026-03-03 00:10:00"],
            [3, 7, "first_solve", "2026-03-03 00:40:01"],
        ]
    },
]
CASES = [
    {"events": []},
    {"events": [[1, 3, "visited", "2026-03-02 10:00:00"], [2, 3, "visited", "2026-03-02 10:00:00"]]},
]


def generate(rng):
    for people, count in ((2, 10), (3, 20), (5, 40), (8, 80), (12, 160), (1, 60)):
        who = world.ids(rng, people)
        now, rows = {i: world.START for i in who}, []
        for i in world.ids(rng, count):
            learner = rng.choice(who)
            now[learner] += timedelta(minutes=rng.choice([1, 5, 15, 25, 30, 30, 31, 45, 200]))
            rows.append([i, learner, rng.choice(["visited", "first_run", "first_solve"]), str(now[learner])])
        # Written down in another order than they happened.
        order = rng.sample(world.first(rows), len(rows))
        yield {"events": sorted([i, *row[1:]] for i, row in zip(order, rows, strict=True))}
