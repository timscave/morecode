"""Gaps of one day and of many, the end of February, and cancelled orders in and around the gaps."""

import world

EXAMPLES = [
    {
        "orders": [
            [1, "paid", "2026-03-02 08:15:00"],
            [2, "paid", "2026-03-03 08:05:00"],
            [3, "cancelled", "2026-03-04 09:00:00"],
            [4, "paid", "2026-03-06 08:20:00"],
            [5, "cancelled", "2026-03-09 10:00:00"],
        ]
    },
    {"orders": [[1, "paid", "2026-02-27 21:00:00"], [2, "paid", "2026-03-02 07:00:00"]]},
]
CASES = [
    {"orders": []},
    {"orders": [[1, "paid", "2026-03-02 08:15:00"]]},
    {"orders": [[1, "cancelled", "2026-03-02 08:15:00"], [2, "refunded", "2026-03-05 08:15:00"]]},
    {"orders": [[i, "paid", f"2026-03-{i:02} 23:59:00"] for i in range(1, 8)]},
]


def generate(rng):
    for count, days in ((6, 12), (10, 20), (20, 30), (40, 60), (100, 90)):
        rows = world.orders(rng, [1], count, days=days)
        yield {"orders": world.only("orders", rows, "id", "status", "ordered_at")}
