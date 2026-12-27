"""What refunds through Kettlebay's assistant cost in a month, and what a mistake or a fraud can cost at its caps: €50
a refund and €100 a customer and month. The numbers are assumptions."""

from visuals import column, records, still

A_DAY, DAYS, MEAN = 300, 30, 28  # refunds a day through the assistant, days in the month, euros a refund on average
ONE_CAP, MONTH_CAP = 50, 100
NOT_DUE = 2  # in 100 refunds pass the rules and were not due (the pan was not dented): assumed
RING = 100  # accounts of one fraud ring, each taking the most it can
PERSON = 4  # euros for a person to check one refund

month = A_DAY * DAYS
not_due = month * NOT_DUE // 100
assert (month, month * MEAN) == (9_000, 252_000)
assert (not_due, not_due * MEAN) == (180, 5_040)
assert RING * MONTH_CAP == 10_000 and RING * MONTH_CAP // ONE_CAP == 200  # at least 200 refunds, each ≤ €50
assert month * PERSON == 36_000

still(
    "Assumed: a ring of 100 accounts takes €10,000 a month at most; a person on each refund €36,000.",
    column(
        records(
            ["a month", "cost"],
            [
                [f"{month:,} refunds", f"€{month * MEAN:,}"],
                [f"{not_due} not due", f"€{not_due * MEAN:,}"],
                ["a ring of 100 at caps", f"≤ €{RING * MONTH_CAP:,}"],
                ["a person on each", f"€{month * PERSON:,}"],
            ],
            focus="cost",
            now=2,
        ),
        title="Caps: €50 a refund, €100 a month",
    ),
)
