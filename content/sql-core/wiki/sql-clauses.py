"""One query on four orders, clause by clause in the order they are worked out."""

from visuals import records, step

ORDERS = [(1, "paid", 7), (2, "paid", 14), (6, "cancelled", 2), (9, "paid", 9)]
COLS = ["id", "status", "total", "doubled"]


def rows(found, doubled=False):
    lines = [[i, status, total, total * 2 if doubled and status == "paid" else ""] for i, status, total in found]
    return lines


step("`FROM orders` takes every row of the table, in no order you can count on.", records(COLS, rows(ORDERS), now=range(4)))
dropped = [n for n, row in enumerate(ORDERS) if row[1] != "paid"]
assert dropped == [2]
step(
    "`WHERE status = 'paid'` looks at each row by itself. The cancelled one is dropped.",
    records(COLS, rows(ORDERS), focus="status", now=[0, 1, 3], bad=dropped, notes={2: "dropped"}),
)
step(
    "`SELECT total * 2 AS doubled` works out the new column, for the rows that are left.",
    records(COLS, rows(ORDERS, True), focus="doubled", now=[0, 1, 3], bad=dropped, notes={2: "dropped"}),
)
kept = sorted((row for row in ORDERS if row[1] == "paid"), key=lambda row: -row[2])
assert [row[0] for row in kept] == [2, 9, 1]
step(
    "`ORDER BY doubled DESC` sorts them. It comes last, so it knows the new name.",
    records(COLS, rows([*kept, ORDERS[2]], True), focus="doubled", done=[0, 1, 2], bad=3, notes={3: "dropped"}),
)
