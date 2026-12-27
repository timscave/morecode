"""Addresses with other capitals and spaces, the same person three times, and rows without an address."""

import world

EXAMPLES = [
    {
        "customers": [
            [1, "Rosa", "rosa@mail.test"],
            [2, "Bram", "bram@post.test"],
            [3, "Ilse", None],
            [4, "Rosa M.", "ROSA@mail.test"],
            [5, "Dario", None],
            [6, "R.", " rosa@mail.test "],
        ]
    },
    {"customers": [[3, "Hana", "hana@mail.test"], [7, "Hana", "hana@post.test"], [8, "Milo", "HANA@post.test"]]},
]
CASES = [
    {"customers": []},
    {"customers": [[1, "Hana", None], [2, "Hana", None]]},
    {"customers": [[2, "Uma", "UMA@MAIL.TEST"], [3, "Uma", "uma@mail.test"]]},
]


def generate(rng):
    for count in (6, 10, 20, 50, 120):
        rows = world.only("customers", world.customers(rng, count), "id", "name", "email")
        for row in rows:
            if row[2]:
                row[2] = rng.choice([row[2], row[2], row[2].upper(), f" {row[2]}", f"{row[2].title()} "])
        yield {"customers": rows}
