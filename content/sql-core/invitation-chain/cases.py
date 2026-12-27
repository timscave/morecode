"""Long chains, wide ones, chains of one, and learners who joined before the one who invited them."""

import world

EXAMPLES = [
    {
        "learners": [
            [1, "Nour", None],
            [2, "Ivo", 1],
            [3, "Mei", 1],
            [4, "Lena", 2],
            [5, "Otis", None],
            [6, "Ines", 4],
        ]
    },
    {"learners": [[2, "Vera", 9], [5, "Hana", None], [9, "Milo", 5]]},
]
CASES = [
    {"learners": []},
    {"learners": [[1, "Uma", None], [2, "Uma", None]]},
    {"learners": [[i, world.NAMES[i % 33], i - 1 or None] for i in range(1, 41)]},
]


def generate(rng):
    for count in (6, 10, 20, 40, 100):
        rows = world.only("learners", world.learners(rng, count), "id", "name", "invited_by")
        # Ids in another order than the invitations.
        new = dict(zip(world.first(rows), rng.sample(range(1, 3 * count), count), strict=True))
        new[None] = None
        yield {"learners": sorted([new[i], name, new[by]] for i, name, by in rows)}
