"""Walk-ins that would lift the average, customers with nothing paid, and equal spenders."""

import world

EXAMPLES = [
    {
        "customers": [[1, "Rosa"], [2, "Bram"], [3, "Ilse"], [4, "Dario"]],
        "orders": [
            [1, 1, "paid", "10.00"],
            [2, 1, "paid", "12.00"],
            [3, 2, "paid", "15.00"],
            [4, 3, "paid", "5.00"],
            [5, 4, "cancelled", "80.00"],
            [6, None, "paid", "30.00"],
        ],
    },
    {
        "customers": [[1, "Hana"], [2, "Otis"], [3, "Uma"]],
        "orders": [[1, 1, "paid", "9.00"], [2, 2, "paid", "9.00"], [3, 3, "paid", "3.00"]],
    },
]
CASES = [
    {"customers": [], "orders": []},
    {"customers": [[1, "Hana"]], "orders": [[1, 1, "paid", "9.00"]]},
    {"customers": [[1, "Hana"], [2, "Otis"]], "orders": [[1, None, "paid", "9.00"], [2, 2, "refunded", "4.00"]]},
]


def generate(rng):
    for people, count in ((4, 10), (6, 18), (10, 30), (20, 60), (40, 150)):
        rows = world.customers(rng, people)
        orders = world.orders(rng, world.first(rows), count)
        yield {
            "customers": world.only("customers", rows, "id", "name"),
            "orders": world.only("orders", orders, "id", "customer_id", "status", "total"),
        }
