"""Learners who solved everything, who miss one, and who solved the same one again and again."""

import world

EXAMPLES = [
    {
        "problems": [[1, "Two Bowls"], [2, "Lost Keys"], [3, "Train Yard"]],
        "submissions": [
            [1, 1, 1, "accepted"],
            [2, 1, 2, "accepted"],
            [3, 1, 3, "accepted"],
            [4, 2, 1, "accepted"],
            [5, 2, 1, "accepted"],
            [6, 2, 2, "accepted"],
            [7, 2, 3, "wrong answer"],
        ],
    },
    {
        "problems": [[4, "Paper Maze"]],
        "submissions": [[1, 7, 4, "wrong answer"], [2, 7, 4, "accepted"], [3, 9, 4, "accepted"], [5, 8, 4, None]],
    },
]
CASES = [
    {"problems": [], "submissions": []},
    {"problems": [[1, "Two Bowls"]], "submissions": []},
]


def generate(rng):
    for learners, problems, count in ((3, 3, 14), (4, 3, 20), (4, 4, 30), (6, 5, 70), (8, 6, 100), (20, 4, 160)):
        rows = world.problems(rng, problems)
        who = world.ids(rng, learners)
        found = world.submissions(rng, who, world.first(rows), count)
        found = world.only("submissions", found, "id", "learner_id", "problem_id", "status")
        last = found[-1][0]
        found += [[last + n, who[0], row[0], "accepted"] for n, row in enumerate(rows, 1)]
        yield {"problems": world.only("problems", rows, "id", "title"), "submissions": found}
