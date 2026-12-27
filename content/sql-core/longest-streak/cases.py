"""Streaks over the end of a month, several solves on one day, and failed days inside a run."""

import world

EXAMPLES = [
    {
        "submissions": [
            [1, 1, "accepted", "2026-03-02 09:00:00"],
            [2, 1, "accepted", "2026-03-03 09:20:00"],
            [3, 1, "accepted", "2026-03-03 21:00:00"],
            [4, 1, "accepted", "2026-03-04 20:00:00"],
            [5, 1, "accepted", "2026-03-07 08:00:00"],
            [6, 2, "accepted", "2026-03-02 18:00:00"],
            [7, 2, "wrong answer", "2026-03-03 18:00:00"],
            [8, 2, "accepted", "2026-03-04 18:00:00"],
        ]
    },
    {
        "submissions": [
            [1, 5, "accepted", "2026-02-27 23:59:00"],
            [2, 5, "accepted", "2026-02-28 00:01:00"],
            [3, 5, "accepted", "2026-03-01 12:00:00"],
            [4, 6, "time limit", "2026-03-01 12:00:00"],
        ]
    },
]
CASES = [{"submissions": []}, {"submissions": [[1, 5, "wrong answer", "2026-03-01 12:00:00"], [2, 6, None, "2026-03-01 12:00:00"]]}]


def generate(rng):
    for people, count, days in ((2, 14, 8), (3, 30, 12), (5, 60, 15), (8, 120, 20), (12, 250, 30), (2, 100, 60)):
        rows = world.submissions(rng, world.ids(rng, people), [1], count, days=days)
        yield {"submissions": world.only("submissions", rows, "id", "learner_id", "status", "submitted_at")}
