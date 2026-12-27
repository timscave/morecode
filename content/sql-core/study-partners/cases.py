"""Cities with one, two and many learners, learners with the same name, and some without a city."""

import world

EXAMPLES = [
    {
        "learners": [
            [1, "Nour", "Lisbon"],
            [2, "Ivo", "Oslo"],
            [3, "Mei", "Lisbon"],
            [4, "Lena", None],
            [5, "Otis", "Turin"],
            [6, "Ines", "Oslo"],
        ]
    },
    {"learners": [[2, "Rosa", "Ghent"], [5, "Rosa", "Ghent"], [6, "Abel", "Ghent"], [8, "Uma", None], [9, "Vera", None]]},
]
CASES = [
    {"learners": []},
    {"learners": [[1, "Uma", None], [2, "Vera", None]]},
    {"learners": [[1, "Uma", "Porto"], [2, "Vera", "Graz"]]},
]


def generate(rng):
    for count in (5, 8, 12, 25, 50, 80):
        yield {"learners": world.only("learners", world.learners(rng, count), "id", "name", "city")}
