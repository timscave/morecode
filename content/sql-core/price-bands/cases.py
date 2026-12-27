"""Prices on both limits and next to them, products with no price, and names that repeat."""

import world

EXAMPLES = [
    {
        "products": [
            [1, "Espresso", "2.20"],
            [2, "Flat White", "3.80"],
            [3, "Weekend Crate", "21.00"],
            [4, "Breakfast Box", None],
        ]
    },
    {"products": [[1, "Scone", "2.99"], [2, "Mocha", "3.00"], [3, "Mug", "9.99"], [4, "Teapot", "10.00"]]},
]
CASES = [
    {"products": []},
    {"products": [[1, "Mug", "12.00"], [2, "Mug", "12.00"], [5, "Mug", None]]},
    {"products": [[1, "Water", "0.00"]]},
]


def generate(rng):
    for count in (6, 10, 18, 40, 120):
        rows = world.products(rng, count, unpriced=0.2)
        for row in rng.sample(rows, count // 3):
            row[3] = rng.choice(["3.00", "10.00"])
        yield {"products": world.only("products", rows, "id", "name", "price")}
