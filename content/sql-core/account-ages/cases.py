"""The first and second of a month, the end of February, accounts of several years, and the day itself."""

from datetime import date

import world

EXAMPLES = [
    {
        "learners": [
            [1, "Nour", "2026-01-05"],
            [2, "Ivo", "2026-06-01"],
            [3, "Mei", "2026-06-02"],
            [4, "Lena", "2025-07-01"],
            [5, "Otis", "2024-03-20"],
        ]
    },
    {"learners": [[1, "Uma", "2026-02-28"], [2, "Zeno", "2024-02-29"], [3, "Hana", "2026-07-01"], [4, "Milo", "2025-12-31"]]},
]
CASES = [{"learners": []}, {"learners": [[1, "Uma", "2025-07-02"], [2, "Uma", "2025-06-30"]]}]


def generate(rng):
    for count in (6, 10, 20, 50, 100, 200):
        rows = world.learners(rng, count)
        rows = [[*row[:5], world.day(rng, 1200, date(2023, 3, 18))] for row in rows]
        yield {"learners": world.only("learners", rows, "id", "name", "joined_on")}
