"""Orders at the same moment, higher ids that are older, and customers without an order."""

import world

EXAMPLES = [
    {
        "customers": [[1, "Rosa"], [2, "Bram"], [3, "Ilse"]],
        "orders": [
            [1, 1, "6.90", "2026-03-02 08:15:00"],
            [2, 2, "14.00", "2026-03-05 10:00:00"],
            [3, None, "3.80", "2026-03-09 08:05:00"],
            [4, 1, "2.50", "2026-03-06 08:20:00"],
            [5, 2, "7.00", "2026-03-03 12:00:00"],
        ],
    },
    {
        "customers": [[1, "Hana"], [2, "Hana"]],
        "orders": [
            [7, 1, "9.00", "2026-03-02 09:00:00"],
            [8, 1, "4.00", "2026-03-02 09:00:00"],
            [9, 2, "5.00", "2026-03-02 09:00:00"],
        ],
    },
]
CASES = [
    {"customers": [], "orders": []},
    {"customers": [[1, "Hana"]], "orders": [[1, None, "9.00", "2026-03-02 09:00:00"]]},
]


def generate(rng):
    for people, count, minutes in ((3, 8, 720), (5, 15, 720), (8, 30, 360), (15, 50, 60), (30, 120, 60), (4, 60, 1440)):
        rows = world.customers(rng, people)
        orders = world.orders(rng, world.first(rows), count)
        orders = [[*row[:6], world.moment(rng, 6, minutes=minutes)] for row in orders]
        yield {
            "customers": world.only("customers", rows, "id", "name"),
            "orders": world.only("orders", orders, "id", "customer_id", "total", "ordered_at"),
        }
