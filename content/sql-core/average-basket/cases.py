"""Orders with one row and with many, so that the average of the rows is another number."""

import world

EXAMPLES = [
    {
        "order_items": [
            [1, 1, 2, "2.20"],
            [1, 3, 1, "2.50"],
            [2, 5, 2, "7.00"],
            [3, 2, 1, "3.80"],
        ]
    },
    {"order_items": [[4, 1, 1, "10.00"], [5, 1, 1, "1.00"], [5, 2, 1, "2.00"], [5, 3, 1, "3.00"], [6, 4, 1, "4.00"]]},
]
CASES = [
    {"order_items": []},
    {"order_items": [[1, 1, 3, "0.10"]]},
    {"order_items": [[1, 1, 1, "5.00"], [2, 1, 1, "5.00"], [3, 1, 1, "0.01"]]},
]


def generate(rng):
    for orders, products in ((3, 4), (5, 5), (8, 6), (15, 10), (30, 12), (60, 20)):
        yield {"order_items": world.order_items(rng, world.ids(rng, orders), world.ids(rng, products))}
