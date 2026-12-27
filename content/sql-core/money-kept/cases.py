"""Orders with no refund, a part of it, and all of it."""

import world

EXAMPLES = [
    {
        "orders": [
            [1, "paid", "14.00", None],
            [2, "cancelled", "9.50", None],
            [3, "refunded", "12.50", "5.50"],
            [4, "refunded", "7.00", "7.00"],
        ]
    },
    {"orders": [[7, "paid", "3.80", None], [9, "paid", "20.00", "0.00"]]},
]
CASES = [
    {"orders": []},
    {"orders": [[1, "cancelled", "30.00", None]]},
    {"orders": [[1, "refunded", "30.00", "0.10"], [2, "paid", "0.00", None]]},
]


def generate(rng):
    for count in (6, 10, 20, 50, 150):
        rows = world.orders(rng, [1, 2, 3], count)
        yield {"orders": world.only("orders", rows, "id", "status", "total", "refunded")}
