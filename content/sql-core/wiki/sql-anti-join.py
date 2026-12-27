"""Customers look for an order, and the ones who find none are the answer."""

from visuals import records, step

CUSTOMERS = [(1, "Rosa"), (2, "Bram"), (3, "Ilse"), (4, "Dario"), (5, "Rosa")]
ORDERS = [(1, 1), (2, 2), (3, None), (5, 1), (6, 3), (9, 1)]
COLS = ["id", "name", "orders found"]
found = {who: [i for i, by in ORDERS if by == who] for who, _ in CUSTOMERS}
none = [n for n, (who, _) in enumerate(CUSTOMERS) if not found[who]]
assert none == [3, 4] and found[1] == [1, 5, 9]


def rows(known):
    return [[who, name, (", ".join(map(str, found[who])) or "NULL") if known else ""] for who, name in CUSTOMERS]


step("Five customers. Who of them has never ordered?", records(COLS, rows(False)))
step(
    "`LEFT JOIN orders` looks up the orders of each. Dario and the second Rosa find none, and get NULL.",
    records(COLS, rows(True), focus="orders found", open=none),
)
step(
    "`WHERE o.id IS NULL` drops everybody who found something. What is left is the answer.",
    records(COLS, rows(True), done=none, bad=[n for n in range(5) if n not in none]),
)
