"""A still drawing: the test on the second table in ON, and in WHERE."""

from visuals import column, records, still

CUSTOMERS = ["Rosa", "Bram", "Ilse", "Dario"]
ORDERS = [("Rosa", 1, "paid"), ("Bram", 2, "paid"), ("Ilse", 6, "cancelled")]


def left_join(orders):
    found = []
    for name in CUSTOMERS:
        mine = [[name, i, status] for who, i, status in orders if who == name]
        found += mine or [[name, "NULL", "NULL"]]
    return found


in_on = left_join([row for row in ORDERS if row[2] == "paid"])
joined = left_join(ORDERS)
lost = [n for n, row in enumerate(joined) if row[2] != "paid"]
assert len(in_on) == 4 and lost == [2, 3]
COLS = ["name", "order", "status"]
still(
    "All customers with their paid orders. Ilse's order was cancelled, and Dario has none.",
    column(records(COLS, in_on), title="ON … AND paid", note="No paid order: the customer stays, with NULL."),
    column(
        records(COLS, joined, bad=lost, notes={n: "dropped" for n in lost}),
        title="WHERE paid",
        note="NULL is not 'paid', so it drops what the LEFT JOIN kept.",
    ),
)
