"""Sales on the edges of the month, sales in other months, and orders that were cancelled."""

from datetime import datetime

import world

EXAMPLES = [
    {
        "products": [[1, "Espresso"], [2, "Croissant"], [3, "Mug"], [4, "Pencil"]],
        "orders": [
            [1, "paid", "2026-03-10 09:00:00"],
            [2, "cancelled", "2026-03-12 09:00:00"],
            [3, "paid", "2026-02-27 17:00:00"],
        ],
        "order_items": [[1, 1], [2, 1], [2, 2], [3, 3]],
    },
    {
        "products": [[5, "Scone"], [6, "Mocha"], [7, "Teapot"]],
        "orders": [
            [1, "paid", "2026-03-01 00:00:00"],
            [2, "paid", "2026-03-31 21:00:00"],
            [3, "paid", "2026-04-01 00:00:00"],
        ],
        "order_items": [[1, 5], [2, 6], [3, 7]],
    },
]
CASES = [
    {"products": [], "orders": [], "order_items": []},
    {"products": [[1, "Mug"], [2, "Mug"]], "orders": [], "order_items": []},
    {
        "products": [[1, "Mug"], [2, "Napkins"]],
        "orders": [[1, "paid", "2025-03-15 10:00:00"], [2, "refunded", "2026-03-15 10:00:00"]],
        "order_items": [[1, 1], [2, 1]],
    },
]


def generate(rng):
    for products, count in ((5, 6), (8, 10), (15, 14), (30, 20), (60, 50)):
        rows = world.products(rng, products)
        orders = world.orders(rng, [1], count, days=70)
        orders = [[*row[:6], world.moment(rng, 70, datetime(2026, 2, 10))] for row in orders]
        items = world.order_items(rng, world.first(orders), world.first(rows), most=2)
        yield {
            "products": world.only("products", rows, "id", "name"),
            "orders": world.only("orders", orders, "id", "status", "ordered_at"),
            "order_items": world.only("order_items", items, "order_id", "product_id"),
        }
