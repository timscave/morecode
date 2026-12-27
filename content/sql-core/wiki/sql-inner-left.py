"""A still drawing: the same four orders, joined two ways."""

from visuals import column, records, still

NAMES = {1: "Rosa", 2: "Bram"}
ORDERS = [(1, 1), (2, 2), (3, None), (9, 1)]
left = [[i, NAMES.get(who, "NULL")] for i, who in ORDERS]
inner = [[i, NAMES[who]] for i, who in ORDERS if who in NAMES]
assert len(inner) == 3 and left[2] == [3, "NULL"]

still(
    "Order 3 has no customer. The two joins differ in that row only.",
    column(records(["id", "customer_id"], [[i, who or "NULL"] for i, who in ORDERS], now=2), title="orders"),
    column(records(["id", "name"], inner), title="JOIN", note="Three rows: order 3 is gone."),
    column(records(["id", "name"], left, now=2), title="LEFT JOIN", note="Four rows: every order stays."),
)
