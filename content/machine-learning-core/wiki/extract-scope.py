"""What to ask before designing Tallyford's extraction, and what to leave out. The numbers are assumptions."""

from visuals import column, records, still

MONTH, SECONDS, HOURS = 1_000_000, 72, 160  # invoices a month, a person's seconds an invoice now, hours a person works a month
assert MONTH * SECONDS // 3600 == 20_000 and MONTH * SECONDS // 3600 // HOURS == 125

still(
    "Assumed: a million invoices a month, 72 seconds each by hand today: 20,000 hours, 125 people.",
    column(
        records(
            ["ask", "Tallyford"],
            [
                ["how many?", "1M a month"],
                ["which fields?", "12, and lines"],
                ["by hand now?", "72 s each"],
                ["how fast?", "next morning"],
                ["worse?", "wrong, not empty"],
            ],
        ),
        title="Ask first",
    ),
    column(
        records(
            ["left out", "why"],
            [
                ["paying them", "another system"],
                ["receipts", "other fields"],
                ["contracts", "other task"],
            ],
        ),
        title="Say these are out",
    ),
)
