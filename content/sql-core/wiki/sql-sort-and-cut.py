"""ORDER BY and LIMIT: sort by price, break the tie by id, keep three."""

from visuals import records, step

FOUND = [(3, "Mug", "9.00"), (7, "Scone", "2.50"), (1, "Espresso", "2.20"), (4, "Croissant", "2.50"), (5, "Cocoa", "2.50")]
COLS = ["id", "name", "price"]


def table(rows, **marks):
    return records(COLS, rows, focus="price", **marks)


by_price = sorted(FOUND, key=lambda row: float(row[2]))
right = sorted(FOUND, key=lambda row: (float(row[2]), row[0]))
assert [row[0] for row in by_price] == [1, 7, 4, 5, 3] and [row[0] for row in right] == [1, 4, 5, 7, 3]
step("Five products, as the table happens to give them. We want the three cheapest.", table(FOUND))
step(
    "`ORDER BY price`: three of them cost 2.50, and nothing says which of those comes first.",
    table(by_price, open=[1, 2, 3], notes={1: "tie", 2: "tie", 3: "tie"}),
)
step("`ORDER BY price, id`: the smaller id goes first. Now there is one order only.", table(right, now=[1, 2, 3]))
step(
    "`LIMIT 3` keeps the first three rows. It cuts right through the tie, and we know where.",
    table(right, done=[0, 1, 2], bad=[3, 4], notes={3: "cut", 4: "cut"}),
)
