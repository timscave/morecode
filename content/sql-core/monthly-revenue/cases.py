"""The same month of two years, the first and the last moment of a month, and months with nothing paid."""

from datetime import datetime

import world

EXAMPLES = [
    {
        "orders": [
            [1, "paid", "6.90", "2026-03-02 08:15:00"],
            [2, "paid", "14.00", "2026-03-31 23:59:59"],
            [3, "paid", "3.80", "2026-04-01 00:00:00"],
            [4, "cancelled", "50.00", "2026-05-10 12:00:00"],
        ]
    },
    {"orders": [[1, "paid", "10.00", "2025-03-14 10:00:00"], [2, "paid", "20.00", "2026-03-14 10:00:00"], [3, "refunded", "9.00", "2026-03-15 10:00:00"]]},
]
CASES = [
    {"orders": []},
    {"orders": [[1, "cancelled", "10.00", "2026-03-14 10:00:00"]]},
    {"orders": [[1, "paid", "0.00", "2026-02-28 10:00:00"], [2, "paid", "5.00", "2025-12-31 23:00:00"], [3, "paid", "5.00", "2026-01-01 00:30:00"]]},
]


def generate(rng):
    for count, days in ((8, 90), (15, 200), (30, 500), (60, 800), (150, 400)):
        rows = world.orders(rng, [1], count)
        rows = [[*row[:6], world.moment(rng, days, datetime(2024, 11, 20))] for row in rows]
        yield {"orders": world.only("orders", rows, "id", "status", "total", "ordered_at")}
