"""A shared first place, one wage only, and wages not agreed yet."""

import world

EXAMPLES = [
    {"staff": [[1, "Greta", "24.00"], [2, "Pavel", "15.00"], [3, "Suki", "15.00"], [4, "Tomas", "17.50"]]},
    {"staff": [[1, "Wren", "18.00"], [2, "Yara", None], [3, "Zeno", "18.00"], [4, "Milo", "13.50"]]},
    {"staff": [[1, "Hana", "16.00"], [2, "Otis", "16.00"]]},
]
CASES = [
    {"staff": []},
    {"staff": [[1, "Hana", None]]},
    {"staff": [[1, "Hana", None], [2, "Vera", "14.00"]]},
    {"staff": [[1, "Hana", "14.50"], [2, "Vera", "14.00"]]},
]


def generate(rng):
    for count in (5, 8, 15, 40, 100):
        yield {"staff": world.only("staff", world.staff(rng, count), "id", "name", "hourly_wage")}
