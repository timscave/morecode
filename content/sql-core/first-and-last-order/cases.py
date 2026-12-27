"""Customers with one order, orders at the same moment, and totals that go down with time."""

import world

EXAMPLES = [
    {
        "orders": [
            [1, 1, "6.90", "2026-03-02 08:15:00"],
            [2, 2, "14.00", "2026-03-02 10:00:00"],
            [3, None, "3.80", "2026-03-03 08:05:00"],
            [5, 1, "12.50", "2026-03-03 19:00:00"],
            [9, 1, "8.80", "2026-03-06 08:20:00"],
        ]
    },
    {"orders": [[1, 4, "9.00", "2026-03-05 12:00:00"], [2, 4, "5.00", "2026-03-04 12:00:00"], [3, 4, "7.00", "2026-03-05 12:00:00"]]},
]
CASES = [{"orders": []}, {"orders": [[1, None, "3.80", "2026-03-03 08:05:00"]]}]


def generate(rng):
    for people, count, minutes in ((2, 8, 720), (4, 14, 720), (6, 25, 480), (10, 50, 240), (25, 100, 60), (3, 60, 720)):
        rows = world.orders(rng, world.ids(rng, people), count)
        rows = [[*row[:6], world.moment(rng, 5, minutes=minutes)] for row in rows]
        yield {"orders": world.only("orders", rows, "id", "customer_id", "total", "ordered_at")}
