"""Days without a submission, the end of a month, and submissions right before and after midnight."""

import world

EXAMPLES = [
    {
        "submissions": [
            [1, "2026-03-02 09:00:00"],
            [2, "2026-03-02 18:00:00"],
            [3, "2026-03-03 09:10:00"],
            [4, "2026-03-05 18:30:00"],
            [5, "2026-03-05 20:00:00"],
            [6, "2026-03-05 21:00:00"],
        ]
    },
    {"submissions": [[1, "2026-02-28 23:59:59"], [2, "2026-03-01 00:00:00"], [3, "2026-03-01 12:00:00"]]},
]
CASES = [{"submissions": []}, {"submissions": [[1, "2026-03-01 12:00:00"]]}]


def generate(rng):
    for count, days in ((6, 6), (10, 9), (20, 14), (40, 20), (80, 30), (200, 45)):
        rows = world.submissions(rng, [1], [1], count, days=days)
        yield {"submissions": world.only("submissions", rows, "id", "submitted_at")}
