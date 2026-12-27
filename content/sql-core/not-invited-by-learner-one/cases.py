"""Invitations by learner 1, by others and by nobody."""

import world

EXAMPLES = [
    {
        "learners": [
            [1, "Nour", None],
            [2, "Ivo", 1],
            [3, "Mei", 1],
            [4, "Lena", 2],
            [5, "Otis", None],
        ]
    },
    {"learners": [[1, "Hana", 3], [3, "Milo", None], [6, "Vera", 3]]},
]
CASES = [
    {"learners": []},
    {"learners": [[1, "Quinn", None], [2, "Sami", 1], [3, "Sami", 1]]},
]


def generate(rng):
    for count in (6, 9, 14, 25, 50, 120):
        rows = world.only("learners", world.learners(rng, count), "id", "name", "invited_by")
        rows = [[1, "Edda", None], *([i + 1, name, by and by + 1] for i, name, by in rows)]
        for row in rng.sample(rows[1:], count // 3):
            row[2] = 1
        yield {"learners": rows}
    yield {"learners": [[i, "Uma", None] for i in range(1, 8)]}
