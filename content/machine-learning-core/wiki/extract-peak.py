"""Tallyford's invoices a working day, on a usual day and in the last five working days of a month, when 4 in 10 of
them arrive. The shares are assumptions."""

from visuals import bars, column, still

MONTH, DAYS, LAST, SHARE = 1_000_000, 20, 5, 40  # invoices, working days, the last days, % that come in them
usual = MONTH * (100 - SHARE) // 100 // (DAYS - LAST)
peak = MONTH * SHARE // 100 // LAST
assert (usual, peak) == (40_000, 80_000)

still(
    "Assumed: 40,000 invoices a working day, 80,000 in a month's last five; so does people's queue.",
    column(
        bars(("a usual day", usual, f"{usual:,}", "file"), ("month end", peak, f"{peak:,}", "file", "now")),
        title="Invoices a working day",
    ),
)
