"""A still drawing: two runs without ORDER BY, and one with it."""

from visuals import column, records, still

TOTALS = {1: "6.90", 2: "14.00", 3: "3.80"}


def table(order, **marks):
    return records(["id", "total"], [[i, TOTALS[i]] for i in order], **marks)


still(
    "The same three orders. Only `ORDER BY` promises which one comes first.",
    column(table([2, 1, 3]), title="No ORDER BY", note="One day this."),
    column(table([3, 2, 1]), title="No ORDER BY", note="Another day this. Both are right."),
    column(table([1, 2, 3], done=[0, 1, 2]), title="ORDER BY id", note="Always this."),
)
