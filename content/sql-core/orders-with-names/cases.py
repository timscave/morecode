"""Orders with and without a customer, customers with the same name, and some who never ordered."""

import world

EXAMPLES = [
    {
        "customers": [[1, "Rosa"], [2, "Bram"], [3, "Ilse"]],
        "orders": [[1, 1, "6.90"], [2, 2, "14.00"], [3, None, "3.80"], [5, 1, "12.50"]],
    },
    {"customers": [[4, "Hana"], [9, "Hana"]], "orders": [[1, 9, "5.00"], [2, 4, "5.00"], [7, None, "5.00"]]},
]
CASES = [
    {"customers": [], "orders": []},
    {"customers": [], "orders": [[1, None, "2.00"], [2, None, "2.00"]]},
    {"customers": [[1, "Rosa"]], "orders": []},
]


def generate(rng):
    for people, count in ((3, 6), (5, 12), (8, 25), (20, 60), (40, 150)):
        rows = world.customers(rng, people)
        orders = world.orders(rng, world.first(rows), count)
        yield {
            "customers": world.only("customers", rows, "id", "name"),
            "orders": world.only("orders", orders, "id", "customer_id", "total"),
        }
