"""Problems with exactly three accepted rows, many failed ones, and one learner who repeats."""

import world

EXAMPLES = [
    {
        "submissions": [
            [1, 1, 10, "accepted"],
            [2, 2, 10, "accepted"],
            [3, 3, 10, "accepted"],
            [4, 1, 20, "wrong answer"],
            [5, 1, 20, "accepted"],
            [6, 2, 20, "accepted"],
            [7, 3, 20, None],
        ]
    },
    {
        "submissions": [
            [1, 4, 7, "accepted"],
            [2, 4, 7, "accepted"],
            [3, 4, 7, "accepted"],
            [5, 6, 7, "accepted"],
            [6, 6, 8, "accepted"],
        ]
    },
]
CASES = [
    {"submissions": []},
    {"submissions": [[i, i, 5, "time limit"] for i in range(1, 6)]},
]


def generate(rng):
    for problems, count in ((3, 12), (4, 16), (5, 25), (8, 40), (12, 80), (20, 200)):
        rows = world.submissions(rng, [1, 2, 3, 4], world.ids(rng, problems), count)
        yield {"submissions": world.only("submissions", rows, "id", "learner_id", "problem_id", "status")}
