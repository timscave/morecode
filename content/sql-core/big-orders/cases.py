"""Orders around the limit of 50.00, with every status."""

import world

EXAMPLES = [
    {
        "orders": [
            [1, 4, "paid", "62.50"],
            [2, 7, "paid", "18.00"],
            [3, 4, "cancelled", "75.00"],
            [4, None, "paid", "50.00"],
        ]
    },
    {"orders": [[5, 2, "paid", "49.99"], [6, 2, "refunded", "120.00"], [8, 9, "paid", "50.01"]]},
]
CASES = [
    {"orders": []},
    {"orders": [[1, 1, "cancelled", "90.00"], [2, 1, "paid", "10.00"]]},
]


def generate(rng):
    for count in (6, 10, 15, 25, 40, 80, 200):
        rows = world.orders(rng, list(range(1, 9)), count)
        for row in rng.sample(rows, count // 5):
            row[4] = "50.00"  # the limit itself
        yield {"orders": world.only("orders", rows, "id", "customer_id", "status", "total")}
