"""A still drawing: rows of orders become columns of a channel."""

from visuals import column, records, still

ORDERS = [("counter", "paid", 7), ("online", "paid", 14), ("counter", "paid", 4), ("online", "refunded", 12)]


def total(channel, status):
    found = [amount for c, s, amount in ORDERS if (c, s) == (channel, status)]
    return sum(found) if found else "NULL → 0"


rows = [[channel, total(channel, "paid"), total(channel, "refunded")] for channel in ("counter", "online")]
assert rows == [["counter", 11, "NULL → 0"], ["online", 14, 12]]
still(
    "The group makes the row, and the condition makes the column.",
    column(records(["channel", "status", "total"], ORDERS), title="orders"),
    column(
        records(["channel", "paid", "refunded"], rows, open=0),
        title="A row for each channel",
        note="The counter has no refund. The sum of no rows is NULL.",
    ),
)
