"""People's hours a month at Tallyford: all invoices by hand today, and with the reader, the fields under 0.995, the
first invoices of new suppliers, and calls about a changed bank account. The shares are assumptions."""

from visuals import bars, column, still

MONTH, FIELDS, HOURS = 1_000_000, 12, 160
TODAY = MONTH * 72 // 3600  # 72 seconds an invoice by hand
LOOK = MONTH * FIELDS * 6 // 100 * 10 // 3600  # 6 fields in 100 under 0.995 after checks, 10 seconds each
NEW = MONTH * 2 // 100 * 72 // 3600  # 2 invoices in 100 from a supplier's first three, checked whole
CALLS = 300 * 10 // 60  # 300 changed bank accounts a month, a 10-minute call each
assert (TODAY, LOOK, NEW, CALLS) == (20_000, 2_000, 400, 50)
total = LOOK + NEW + CALLS
assert total == 2_450 and round(total / HOURS, 1) == 15.3 and TODAY // HOURS == 125

still(
    "Assumed: 20,000 hours by hand today, 2,450 with the reader: about 16 people instead of 125.",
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
