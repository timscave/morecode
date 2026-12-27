"""Orders with several items and several payments, equal payments, and orders with neither."""

import world

EXAMPLES = [
    {
        "orders": [[1, "paid"], [2, "paid"], [3, "cancelled"]],
        "order_items": [[1, 1, 2, "2.20"], [1, 3, 1, "2.50"], [2, 5, 2, "7.00"], [3, 1, 1, "2.20"]],
        "payments": [[1, 1, "4.00"], [2, 1, "2.90"], [3, 2, "7.00"], [4, 2, "7.00"]],
    },
    {
        "orders": [[4, "paid"], [6, "refunded"], [7, "paid"]],
        "order_items": [[4, 2, 1, "3.80"], [4, 3, 1, "3.80"], [7, 1, 1, "2.20"]],
        "payments": [[1, 4, "7.60"], [2, 6, "5.00"]],
    },
]
CASES = [
    {"orders": [], "order_items": [], "payments": []},
    {"orders": [[1, "paid"]], "order_items": [], "payments": []},
]


def generate(rng):
    for count in (4, 7, 12, 20, 40, 80):
        orders = world.orders(rng, [1], count)
        which = [row[0] for row in orders if rng.random() < 0.85]
        items = world.order_items(rng, which, [1, 2, 3, 4, 5], most=3)
        payments = []
        for order in world.first(orders):
            for _ in range(rng.choice([0, 1, 1, 2, 3])):
                payments.append([len(payments) + 1, order, rng.choice(["5.00", "7.50", world.money(rng)])])
        yield {
            "orders": world.only("orders", orders, "id", "status"),
            "order_items": items,
            "payments": payments,
        }
