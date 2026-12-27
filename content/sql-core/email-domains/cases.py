"""Domains in several spellings, equal counts, and learners without an address."""

import world

EXAMPLES = [
    {
        "learners": [
            [1, "nour@mail.test"],
            [2, "ivo@post.test"],
            [3, None],
            [4, "lena@Mail.test"],
            [5, "otis@post.test"],
            [6, "ines@uni.test"],
            [7, "vera@MAIL.test"],
        ]
    },
    {"learners": [[1, "hana@post.test"], [2, "Milo@mail.test"], [3, None], [4, None], [5, None]]},
]
CASES = [
    {"learners": []},
    {"learners": [[1, None], [2, None]]},
    {"learners": [[1, "a.b@x.mail.test"], [2, "a.b@mail.test"], [3, "mail.test@a.test"]]},
]


def generate(rng):
    for count in (6, 12, 25, 60, 150):
        yield {"learners": world.only("learners", world.learners(rng, count), "id", "email")}
