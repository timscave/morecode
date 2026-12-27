"""Walk-ins, which break NOT IN, and customers without an email."""

import world

EXAMPLES = [
    {
        "customers": [
            [1, "Rosa", "rosa@mail.test"],
            [2, "Bram", "bram@post.test"],
            [3, "Ilse", None],
            [4, "Dario", "dario@mail.test"],
        ],
        "orders": [[1, 1], [2, 2], [3, None], [5, 1]],
    },
    {"customers": [[1, "Hana", None], [2, "Milo", "milo@mail.test"]], "orders": [[2, 2]]},
]
CASES = [
    {"customers": [], "orders": [[1, None]]},
    {"customers": [[1, "Rosa", None], [2, "Rosa", None]], "orders": []},
    {"customers": [[1, "Rosa", "rosa@mail.test"]], "orders": [[1, None]]},
    {"customers": [[1, "Rosa", "rosa@mail.test"]], "orders": [[1, 1], [2, 1]]},
]


def generate(rng):
    for people, count in ((4, 4), (8, 8), (15, 15), (40, 40), (100, 120)):
        rows = world.customers(rng, people)
        orders = world.orders(rng, world.first(rows), count)
        yield {
            "customers": world.only("customers", rows, "id", "name", "email"),
            "orders": world.only("orders", orders, "id", "customer_id"),
        }
