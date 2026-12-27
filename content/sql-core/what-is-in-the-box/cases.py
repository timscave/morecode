"""Boxes in boxes, ingredients reached in several ways, and ways that look the same."""

import world

EXAMPLES = [
    {
        "products": [[1, "Espresso"], [3, "Croissant"], [4, "Rye Loaf"], [6, "Breakfast Box"], [7, "Weekend Crate"]],
        "product_parts": [[6, 1, 1], [6, 3, 2], [7, 4, 1], [7, 6, 2]],
    },
    {
        "products": [[1, "Pencil"], [2, "Small Set"], [3, "Large Set"], [4, "Office Set"]],
        "product_parts": [[2, 1, 2], [3, 1, 2], [4, 1, 5], [4, 2, 1], [4, 3, 1]],
    },
]
CASES = [
    {"products": [], "product_parts": []},
    {"products": [[1, "Mug"], [2, "Pencil"]], "product_parts": []},
    {
        "products": [[i, f"Box {i}"] for i in range(1, 9)],
        "product_parts": [[i, i - 1, 2] for i in range(2, 9)],
    },
]


def generate(rng):
    for count, most in ((5, 2), (7, 2), (9, 3), (12, 3), (16, 2)):
        rows = [[i, f"{rng.choice(world.SECOND)} {i}"] for i in world.ids(rng, count)]
        found = world.first(rows)
        parts = []
        for at in range(count // 3, count):  # a part has a smaller id, so there is no circle
            for part in sorted(rng.sample(found[:at], rng.randint(1, min(most, at)))) if at else []:
                parts.append([found[at], part, rng.randint(1, 3)])
        yield {"products": rows, "product_parts": parts}
