"""Categories with one product and with many, unsold products, and two products with one name."""

import world

EXAMPLES = [
    {
        "products": [[1, "Espresso", "coffee"], [2, "Flat White", "coffee"], [3, "Croissant", "bakery"], [4, "Mug", "shop"]],
        "order_items": [[1, 1, 2, "2.00"], [1, 3, 1, "2.50"], [2, 2, 3, "4.00"], [3, 3, 2, "2.50"]],
    },
    {
        "products": [[1, "Mug", "shop"], [2, "Mug", "shop"], [3, "Pencil", "shop"]],
        "order_items": [[1, 1, 1, "8.00"], [1, 2, 1, "8.00"], [2, 3, 8, "1.00"]],
    },
]
CASES = [
    {"products": [], "order_items": []},
    {"products": [[1, "Mug", "shop"], [2, "Scone", "bakery"]], "order_items": []},
]


def generate(rng):
    for products, orders in ((4, 4), (6, 8), (10, 12), (20, 20), (30, 50), (50, 30)):
        rows = world.products(rng, products)
        yield {
            "products": world.only("products", rows, "id", "name", "category"),
            "order_items": world.order_items(rng, world.ids(rng, orders), world.first(rows), most=3),
        }
