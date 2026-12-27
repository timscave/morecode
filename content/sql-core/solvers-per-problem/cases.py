"""Learners who try again, who solve twice, and problems that nobody solved."""

import world

EXAMPLES = [
    {
        "submissions": [
            [1, 1, 10, "wrong answer"],
            [2, 1, 10, "accepted"],
            [3, 2, 10, "accepted"],
            [4, 2, 10, "accepted"],
            [5, 3, 10, None],
            [6, 1, 20, "time limit"],
            [7, 1, 20, "wrong answer"],
        ]
    },
    {"submissions": [[1, 5, 3, "accepted"], [2, 6, 4, "accepted"]]},
]
CASES = [
    {"submissions": []},
    {"submissions": [[1, 1, 1, None], [2, 1, 1, None]]},
]


def generate(rng):
    for learners, problems, count in ((2, 2, 8), (3, 3, 15), (4, 4, 25), (6, 8, 60), (10, 12, 150), (15, 3, 90)):
        rows = world.submissions(rng, world.ids(rng, learners), world.ids(rng, problems), count)
        yield {"submissions": world.only("submissions", rows, "id", "learner_id", "problem_id", "status")}
