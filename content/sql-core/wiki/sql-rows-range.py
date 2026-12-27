"""A still drawing: three rows back, and three days back, when days are missing."""

from visuals import column, records, still

SALES = [(2, 21), (5, 14), (6, 7)]
three_days = [n for n, (day, _) in enumerate(SALES) if SALES[-1][0] - day <= 2]
assert three_days == [1, 2]
table = [[f"{day} March", revenue] for day, revenue in SALES]
still(
    "The last three days up to 6 March. On the 3rd and the 4th nothing was sold.",
    column(
        records(["day", "revenue"], table, bad=0, now=[1, 2]),
        title="ROWS 2 PRECEDING",
        note=f"Three rows, but five days: {sum(r for _, r in SALES)}.",
    ),
    column(
        records(["day", "revenue"], table, done=three_days),
        title="RANGE '2 days'",
        note=f"From the 4th to the 6th: {sum(SALES[n][1] for n in three_days)}.",
    ),
)
