"""Odd and even numbers of values, equal ones, and runtimes that were not measured."""

import world

EXAMPLES = [
    {
        "submissions": [
            [1, 1, "accepted", 40],
            [2, 1, "accepted", 900],
            [3, 1, "accepted", 61],
            [4, 2, "accepted", 52],
            [5, 2, "accepted", 75],
            [6, 2, "wrong answer", 10],
            [7, 3, "wrong answer", 90],
        ]
    },
    {"submissions": [[1, 6, "accepted", None], [2, 6, "accepted", 30], [3, 7, "accepted", None], [4, 8, "accepted", 20], [5, 8, "accepted", 20]]},
]
CASES = [{"submissions": []}, {"submissions": [[1, 6, "accepted", None]]}]


def generate(rng):
    for problems, count in ((2, 10), (3, 18), (5, 35), (8, 70), (12, 160), (1, 45)):
        rows = world.submissions(rng, [1], world.ids(rng, problems), count)
        for row in rows:
            if row[4] and rng.random() < 0.15:
                row[4] = None if rng.random() < 0.5 else row[4] * 20
        yield {"submissions": world.only("submissions", rows, "id", "problem_id", "status", "runtime_ms")}
