"""Ties on every place, roles with few wages, and wages that are not agreed yet."""

import world

EXAMPLES = [
    {
        "staff": [
            [1, "Pavel", "barista", "15.00"],
            [2, "Suki", "barista", "15.00"],
            [3, "Yara", "barista", "14.00"],
            [4, "Zeno", "barista", "13.50"],
            [5, "Hana", "barista", "12.00"],
            [6, "Tomas", "baker", "17.50"],
            [7, "Wren", "baker", None],
        ]
    },
    {"staff": [[1, "Uma", "clerk", "16.00"], [2, "Milo", "clerk", "16.00"], [3, "Vera", "clerk", "16.00"], [4, "Abel", "clerk", "16.00"]]},
]
CASES = [
    {"staff": []},
    {"staff": [[1, "Uma", "clerk", None], [2, "Vera", "baker", None]]},
]


def generate(rng):
    for count in (6, 10, 16, 25, 40, 80, 150):
        yield {"staff": world.only("staff", world.staff(rng, count), "id", "name", "role", "hourly_wage")}
