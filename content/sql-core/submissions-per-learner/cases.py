"""Learners with equally many submissions, and ids that do not follow the time."""

import world

EXAMPLES = [
    {
        "submissions": [
            [1, 1, "2026-03-02 09:00:00"],
            [2, 1, "2026-03-04 20:00:00"],
            [3, 2, "2026-03-02 18:00:00"],
            [4, 3, "2026-03-03 12:00:00"],
            [5, 1, "2026-03-03 09:10:00"],
            [6, 3, "2026-03-06 12:00:00"],
        ]
    },
    {"submissions": [[1, 8, "2026-03-05 10:00:00"], [4, 5, "2026-03-05 10:00:00"]]},
]
CASES = [
    {"submissions": []},
    {"submissions": [[1, 4, "2026-03-05 23:59:59"], [2, 4, "2026-03-05 23:59:58"]]},
]


def generate(rng):
    for learners, count in ((3, 8), (5, 12), (6, 20), (10, 30), (25, 60), (12, 200)):
        who = world.ids(rng, learners)
        rows = world.submissions(rng, who, [1, 2, 3], count)
        yield {"submissions": world.only("submissions", rows, "id", "learner_id", "submitted_at")}
