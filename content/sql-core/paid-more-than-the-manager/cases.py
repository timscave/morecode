"""Equal wages, wages not agreed yet, and people who share a name."""

import world

EXAMPLES = [
    {
        "staff": [
            [1, "Greta", None, "24.00"],
            [2, "Pavel", 1, "15.00"],
            [3, "Tomas", 1, "17.50"],
            [4, "Wren", 3, "18.00"],
            [5, "Zeno", 2, "15.00"],
        ]
    },
    {"staff": [[1, "Hana", None, None], [2, "Otis", 1, "19.00"], [3, "Uma", 2, "21.50"], [4, "Uma", 2, "20.00"], [5, "Kaia", 3, None]]},
]
CASES = [
    {"staff": []},
    {"staff": [[1, "Hana", None, "10.00"], [2, "Hana", 1, "12.00"], [3, "Hana", 1, "12.00"]]},
    {"staff": [[1, "Hana", None, "10.00"], [2, "Otis", None, "12.00"]]},
]


def generate(rng):
    for count in (5, 8, 14, 30, 60, 120):
        rows = world.staff(rng, count)
        yield {"staff": world.only("staff", rows, "id", "name", "manager_id", "hourly_wage")}
