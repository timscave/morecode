"""What refunds through Kettlebay's assistant cost in a month, and what a mistake or a fraud can cost at its caps: €60
a refund and €100 a customer and month. The numbers are assumptions."""

from visuals import column, records, still

A_DAY, DAYS, MEAN = 300, 30, 28  # refunds a day through the assistant, days in the month, euros a refund on average
ONE_CAP, MONTH_CAP = 60, 100
NOT_DUE = 2  # in 100 refunds pass the rules and were not due (the pan was not dented): assumed
RING = 100  # accounts of one fraud ring, each taking the most it can
WAGE = 30  # euros an hour for a person

month = A_DAY * DAYS
not_due = month * NOT_DUE // 100
assert (month, month * MEAN) == (9_000, 252_000)
assert (not_due, not_due * MEAN) == (180, 5_040)
assert RING * MONTH_CAP == 10_000 and -(-RING * MONTH_CAP // ONE_CAP) == 167  # at least 167 refunds, each ≤ €60
# A person checking every refund pays only if it costs less than the refunds not due it would stop: €5,040 over
# 9,000 refunds is €0.56 a check, 67 seconds at €30 an hour. A whole chat's €4 (8 minutes) would be €36,000 a month.
break_even = not_due * MEAN / month
assert round(break_even, 2) == 0.56 and round(break_even / WAGE * 3600) == 67 and month * 4 == 36_000

still(
    "Assumed: a ring of 100 accounts takes €10,000 a month at most; checking each pays under 67 s.",
    column(
        records(
            ["a month", "cost"],
            [
                [f"{month:,} refunds", f"€{month * MEAN:,}"],
                [f"{not_due} not due", f"€{not_due * MEAN:,}"],
                ["a ring of 100 at caps", f"≤ €{RING * MONTH_CAP:,}"],
                ["a check pays under", f"€{break_even:.2f}, 67 s"],
            ],
            focus="cost",
            now=2,
        ),
        title="Caps: €60 a refund, €100 a month",
    ),
)
