"""Categories that sold nothing, that only had cancelled orders, and that tie."""

import world

EXAMPLES = [
    {
        "products": [[1, "coffee"], [2, "coffee"], [3, "bakery"], [4, "shop"], [5, "boxes"]],
        "orders": [[1, "paid"], [2, "paid"], [3, "cancelled"]],
        "order_items": [[1, 1, 2, "2.20"], [1, 3, 1, "2.50"], [2, 2, 1, "3.80"], [3, 4, 2, "7.00"]],
    },
    {
        "products": [[1, "shop"], [2, "bakery"], [3, "coffee"]],
        "orders": [[4, "paid"], [5, "refunded"]],
        "order_items": [[4, 1, 1, "5.00"], [4, 2, 2, "2.50"], [5, 3, 1, "3.00"]],
    },
]
CASES = [
    {"products": [], "orders": [], "order_items": []},
    {"products": [[1, "tea"], [2, "coffee"]], "orders": [], "order_items": []},
]


def generate(rng):
    for products, count in ((4, 5), (6, 8), (10, 15), (15, 30), (30, 60), (12, 90)):
        rows = world.products(rng, products)
        orders = world.orders(rng, [1], count)
        yield {
            "products": world.only("products", rows, "id", "category"),
            "orders": world.only("orders", orders, "id", "status"),
            "order_items": world.order_items(rng, world.first(orders), world.first(rows), most=3),
        }
