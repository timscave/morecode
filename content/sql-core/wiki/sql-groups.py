"""GROUP BY and HAVING on six orders."""

from visuals import records, step

ORDERS = [(1, "counter", "7"), (2, "online", "14"), (3, "counter", "4"), (5, "online", "12"), (6, "counter", "2"), (9, "counter", "9")]
COLS = ["id", "channel", "total"]
grouped = sorted(ORDERS, key=lambda row: row[1])
counts = {name: [int(row[2]) for row in ORDERS if row[1] == name] for name in ("counter", "online")}
assert {name: (len(found), sum(found)) for name, found in counts.items()} == {"counter": (4, 22), "online": (2, 26)}

step("Six orders. The question: how many, and how much money, for **each** channel?", records(COLS, ORDERS))
step(
    "`GROUP BY channel` puts rows with the same channel together: two groups.",
    records(COLS, grouped, focus="channel", now=range(4), open=[4, 5]),
)
step(
    "The aggregates run once for each group: `count(*)` and `sum(total)`. Each group becomes one row.",
    records(COLS, grouped, focus="total", now=range(4), open=[4, 5], notes={0: "4 rows, sum 22", 4: "2 rows, sum 26"}),
)
step(
    "`HAVING count(*) >= 3` looks at the groups. The one with 2 rows is dropped as a whole.",
    records(COLS, grouped, done=range(4), bad=[4, 5], notes={0: "4 rows: kept", 4: "2 rows: dropped"}),
)
