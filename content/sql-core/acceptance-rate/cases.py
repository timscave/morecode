"""Rates that are not whole, that tie, and submissions that are not judged yet."""

import world

EXAMPLES = [
    {
        "submissions": [
            [1, 1, "accepted"],
            [2, 1, "accepted"],
            [3, 1, "wrong answer"],
            [4, 2, "time limit"],
            [5, 2, None],
            [6, 3, "accepted"],
            [7, 4, None],
        ]
    },
    {"submissions": [[1, 9, "accepted"], [2, 9, None], [3, 5, "accepted"], [4, 5, None], [5, 5, "accepted"]]},
]
CASES = [
    {"submissions": []},
    {"submissions": [[1, 1, None], [2, 2, None]]},
    {"submissions": [[i, 1, "accepted" if i == 1 else "wrong answer"] for i in range(1, 9)]},
]


def generate(rng):
    for problems, count in ((3, 10), (4, 18), (6, 30), (10, 70), (15, 200)):
        rows = world.submissions(rng, [1, 2, 3], world.ids(rng, problems), count)
        for row in rng.sample(rows, count // 6):
            row[3] = None
        yield {"submissions": world.only("submissions", rows, "id", "problem_id", "status")}
