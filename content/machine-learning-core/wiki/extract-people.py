"""People's hours a month at Tallyford: all invoices by hand today, and with the reader, the fields under 0.995, the
first invoices of new suppliers, and calls about a changed bank account. The shares are assumptions, and 94 fields
in 100 filled is the one that matters: the made-up month of `extract-calibration` fills 69 with its score alone,
which leaves 31 in 100 to people, 10,333 hours, and 10,783 in all, 67 people. The hours count the 12 fields only:
the lines are filled when their sum closes with the net, and a person looks at them when it doesn't."""

from visuals import bars, column, still

MONTH, FIELDS, HOURS = 1_000_000, 12, 160
TODAY = MONTH * 72 // 3600  # 72 seconds an invoice by hand
LOOK = MONTH * FIELDS * 6 // 100 * 10 // 3600  # 6 fields in 100 under 0.995 after checks, 10 seconds each
NEW = MONTH * 2 // 100 * 72 // 3600  # 2 invoices in 100 from a supplier's first three, checked whole
CALLS = 300 * 10 // 60  # 300 changed bank accounts a month, a 10-minute call each
assert (TODAY, LOOK, NEW, CALLS) == (20_000, 2_000, 400, 50)
total = LOOK + NEW + CALLS
assert total == 2_450 and round(total / HOURS, 1) == 15.3 and TODAY // HOURS == 125
alone = MONTH * FIELDS * 31 // 100 * 10 // 3600 + NEW + CALLS
assert alone == 10_783 and round(alone / HOURS) == 67

still(
    "Assumed: 20,000 hours by hand; 2,450 with the reader if 94 fields in 100 are filled, 15 people.",
    column(
        bars(
            ("today, by hand", TODAY, f"{TODAY:,} h", "person"),
            ("fields under 0.995", LOOK, f"{LOOK:,} h", "shield", "now"),
            ("new suppliers", NEW, f"{NEW} h", "file"),
            ("bank account calls", CALLS, f"{CALLS} h", "phone"),
        ),
        title="People's hours a month",
    ),
)
