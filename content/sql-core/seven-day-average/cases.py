"""Days without a sale, a sale exactly seven days back, and days that only had cancelled orders."""

import world

EXAMPLES = [
    {
        "orders": [
            [1, "paid", "14.00", "2026-03-02 08:15:00"],
            [2, "paid", "7.00", "2026-03-02 17:30:00"],
            [3, "paid", "21.00", "2026-03-04 10:00:00"],
            [4, "cancelled", "50.00", "2026-03-05 10:00:00"],
            [5, "paid", "7.00", "2026-03-09 09:00:00"],
        ]
    },
    {"orders": [[1, "paid", "10.00", "2026-02-27 23:59:00"], [2, "paid", "10.00", "2026-03-05 00:00:00"], [3, "paid", "10.00", "2026-03-06 00:00:00"]]},
]
CASES = [
    {"orders": []},
    {"orders": [[1, "refunded", "10.00", "2026-03-06 12:00:00"]]},
    {"orders": [[i, "paid", "7.00", f"2026-03-{i:02} 12:00:00"] for i in range(1, 16)]},
]


def generate(rng):
    for count, days in ((8, 12), (12, 20), (25, 30), (60, 30), (150, 60)):
        rows = world.orders(rng, [1], count, days=days)
        yield {"orders": world.only("orders", rows, "id", "status", "total", "ordered_at")}
