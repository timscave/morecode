"""Equal revenues, shares that do not add up once rounded, and products that were not sold."""

import world

EXAMPLES = [
    {
        "products": [[1, "Espresso"], [2, "Flat White"], [3, "Croissant"], [4, "Mug"]],
        "order_items": [[1, 1, 2, "2.00"], [1, 3, 2, "2.50"], [2, 2, 3, "4.00"], [3, 3, 2, "2.00"], [3, 2, 1, "5.00"]],
    },
    {
        "products": [[1, "Pencil"], [2, "Scone"], [3, "Mocha"]],
        "order_items": [[1, 1, 1, "4.00"], [1, 2, 2, "2.00"], [2, 3, 1, "4.00"]],
    },
]
CASES = [{"products": [], "order_items": []}, {"products": [[1, "Pencil"]], "order_items": []}]


def generate(rng):
    for products, orders in ((3, 3), (5, 6), (8, 10), (14, 20), (25, 40), (40, 25)):
        rows = world.products(rng, products)
        items = world.order_items(rng, world.ids(rng, orders), world.first(rows), most=3)
        items += [[1000, i, 1, "300.00"] for i in world.first(rows)[:2] if not any(row[1] == i for row in items)]
        yield {"products": world.only("products", rows, "id", "name"), "order_items": items}
