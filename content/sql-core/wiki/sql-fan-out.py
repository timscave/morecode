"""Order 9: its items, its payments, and the four rows they make."""

from visuals import records, step

ITEMS = [("flat white", 380), ("croissants", 500)]
PAID = [("card", 500), ("cash", 380)]
assert sum(a for _, a in ITEMS) == sum(a for _, a in PAID) == 880
joined = [(item, a, by, p) for item, a in ITEMS for by, p in PAID]
assert sum(row[1] for row in joined) == sum(row[3] for row in joined) == 1760
COLS = ["item", "price", "payment", "amount"]


def euros(cents):
    return f"{cents / 100:.2f}"


alone = [[i, euros(a), "", ""] for i, a in ITEMS] + [["", "", by, euros(p)] for by, p in PAID]
full = [[i, euros(a), by, euros(p)] for i, a, by, p in joined]
step("Order 9 has two items, for 8.80 together. Two people paid for it, 8.80 together.", records(COLS, alone))
step("Joined by the order, each item meets each payment. 2 × 2 makes four rows.", records(COLS, full, now=range(4)))
step(
    "The flat white is there twice, and so is every other amount.",
    records(COLS, full, focus="price", bad=[0, 1], notes={0: "3.80", 1: "3.80 again"}),
)
step(
    "`sum(price)` and `sum(amount)` are both 17.60. Add up each side **before** the join.",
    records(COLS, full, bad=range(4), notes={3: "sum: 17.60"}),
)
