"""Prices that tie on the last place, products that are sold out, and prices not decided yet."""

import world

COLUMNS = ("id", "name", "price", "stock")
EXAMPLES = [
    {
        "products": [
            [1, "Espresso", "2.20", 40],
            [2, "Croissant", "2.50", 12],
            [3, "Mug", "9.00", 6],
            [4, "Scone", "2.50", 0],
            [5, "Pencil", "1.10", 30],
            [6, "Notebook", "7.00", 25],
        ]
    },
    {
        "products": [
            [3, "Rye Loaf", "5.50", 2],
            [5, "Breakfast Box", None, 4],
            [8, "Flat White", "3.80", 60],
        ]
    },
]
CASES = [
    {"products": []},
    # Four at the lowest price, and names that sort the other way than the ids.
    {
        "products": [
            [2, "Teapot", "4.00", 1],
            [4, "Sugar Bowl", "4.00", 1],
            [7, "Napkins", "4.00", 9],
            [9, "Coaster", "4.00", 3],
        ]
    },
    {"products": [[1, "Mug", "9.00", 0], [2, "Mug", None, 5]]},
]


def generate(rng):
    for count in (5, 8, 12, 20, 40, 100):
        rows = world.products(rng, count)
        for row in rng.sample(rows, count // 2):
            row[3] = rng.choice(["1.50", "2.00"])
        yield {"products": world.only("products", rows, *COLUMNS)}
