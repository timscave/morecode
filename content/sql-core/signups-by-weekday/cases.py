"""Weekdays that nobody joined on, Sundays, and the same weekday in several weeks."""

import world

EXAMPLES = [
    {
        "learners": [
            [1, "2026-01-05"],
            [2, "2026-01-12"],
            [3, "2026-02-14"],
            [4, "2026-03-01"],
            [5, "2026-03-04"],
        ]
    },
    {"learners": [[1, "2026-03-08"], [2, "2026-03-15"], [3, "2026-03-22"]]},
]
CASES = [{"learners": []}, {"learners": [[i, f"2026-03-{i + 1:02}"] for i in range(1, 8)]}]


def generate(rng):
    for count in (5, 10, 20, 50, 120, 300):
        yield {"learners": world.only("learners", world.learners(rng, count), "id", "joined_on")}
