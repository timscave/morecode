"""Channels that miss a status, and equal totals that must be added twice."""

import world

EXAMPLES = [
    {
        "orders": [
            [1, "counter", "paid", "6.90"],
            [2, "online", "paid", "14.00"],
            [3, "counter", "paid", "3.80"],
            [4, "online", "refunded", "12.50"],
            [5, "counter", "cancelled", "2.20"],
        ]
    },
    {"orders": [[1, "phone", "cancelled", "9.00"], [2, "phone", "cancelled", "9.00"]]},
]
CASES = [
    {"orders": []},
    {"orders": [[1, "counter", "paid", "5.00"], [2, "counter", "paid", "5.00"], [3, "online", "paid", "0.00"]]},
]


def generate(rng):
    for count in (5, 8, 12, 25, 60, 150):
        rows = world.orders(rng, [1, 2, 3], count)
        yield {"orders": world.only("orders", rows, "id", "channel", "status", "total")}
