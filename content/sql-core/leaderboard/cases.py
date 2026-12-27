"""Shared places, learners who solve one problem again, and learners who have solved nothing."""

import world

EXAMPLES = [
    {
        "learners": [[1, "Nour"], [2, "Ivo"], [3, "Mei"], [4, "Lena"]],
        "submissions": [
            [1, 1, 10, "accepted"],
            [2, 1, 20, "accepted"],
            [3, 2, 10, "accepted"],
            [4, 2, 10, "accepted"],
            [5, 3, 10, "accepted"],
            [6, 3, 20, "accepted"],
            [7, 4, 10, "wrong answer"],
        ],
    },
    {
        "learners": [[1, "Uma"], [2, "Uma"], [3, "Zeno"]],
        "submissions": [[1, 3, 5, "accepted"], [2, 2, 5, "accepted"], [3, 1, 6, "accepted"], [4, 1, 7, None]],
    },
]
CASES = [
    {"learners": [], "submissions": []},
    {"learners": [[1, "Uma"]], "submissions": [[1, 1, 5, "time limit"]]},
]


def generate(rng):
    for people, count in ((4, 14), (6, 25), (10, 50), (20, 90), (30, 200), (12, 40)):
        rows = world.learners(rng, people)
        found = world.submissions(rng, world.first(rows), world.ids(rng, 8), count)
        yield {
            "learners": world.only("learners", rows, "id", "name"),
            "submissions": world.only("submissions", found, "id", "learner_id", "problem_id", "status"),
        }
