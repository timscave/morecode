"""A still drawing: which test goes where."""

from visuals import column, records, still

still(
    "Ask what the test is about: one row, or a whole group.",
    column(
        records(["test", "needs"], [["status = 'paid'", "one row"], ["total > 5", "one row"], ["city IS NULL", "one row"]]),
        title="WHERE",
        note="Runs before GROUP BY.",
    ),
    column(
        records(["test", "needs"], [["count(*) >= 3", "the group"], ["sum(total) > 50", "the group"], ["max(total) < 9", "the group"]]),
        title="HAVING",
        note="Runs after GROUP BY.",
    ),
)
