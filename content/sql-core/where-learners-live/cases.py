"""Cities that repeat, and learners without one."""

import world

EXAMPLES = [
    {
        "learners": [
            [1, "Nour", "Lisbon"],
            [2, "Ivo", "Oslo"],
            [3, "Mei", "Lisbon"],
            [4, "Lena", None],
            [5, "Otis", "Ghent"],
        ]
    },
    {"learners": [[1, "Vera", None], [2, "Milo", "Turin"], [3, "Hana", "Turin"], [4, "Sami", None]]},
]
CASES = [
    {"learners": []},
    {"learners": [[1, "Uma", None], [2, "Zeno", None]]},
    {"learners": [[1, "Uma", "Porto"]]},
    {"learners": [[1, "Uma", "Turin"], [2, "Zeno", "Porto"], [3, "Abel", "Graz"], [4, "Ivo", "Porto"]]},
]


def generate(rng):
    for count in (6, 10, 20, 50, 150):
        yield {"learners": world.only("learners", world.learners(rng, count), "id", "name", "city")}
