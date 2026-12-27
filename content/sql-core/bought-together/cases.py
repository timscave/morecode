"""Pairs in one, two and many orders, and different products with one name."""

import world

EXAMPLES = [
    {
        "products": [[1, "Espresso"], [2, "Flat White"], [3, "Croissant"]],
        "order_items": [[1, 1], [1, 3], [2, 1], [2, 2], [2, 3], [3, 2], [3, 3]],
    },
    {
        "products": [[4, "Mug"], [5, "Mug"], [6, "Pencil"]],
        "order_items": [[1, 4], [1, 6], [2, 5], [2, 6], [3, 4], [3, 6]],
    },
]
CASES = [
    {"products": [], "order_items": []},
    {"products": [[1, "Mug"], [2, "Pencil"]], "order_items": [[1, 1], [1, 2], [2, 1], [3, 2]]},
    {"products": [[1, "Mug"], [2, "Mug"], [3, "Pencil"]], "order_items": [[1, 1], [1, 3], [2, 2], [2, 3]]},
]


def generate(rng):
    for products, orders in ((3, 5), (5, 8), (6, 15), (10, 30), (15, 60)):
        rows = world.products(rng, products)
        items = world.order_items(rng, world.ids(rng, orders), world.first(rows))
        yield {
            "products": world.only("products", rows, "id", "name"),
            "order_items": world.only("order_items", items, "order_id", "product_id"),
        }
