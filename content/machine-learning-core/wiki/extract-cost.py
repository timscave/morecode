"""The model's cost a month for a million invoices: a large model on every invoice, a small one taught by it, and the
small one with the hard 15 in 100 sent up to the large one. The prices are assumptions."""

from visuals import bars, column, still

MONTH = 1_000_000
READ, WRITTEN = 3, 15  # assumed euros a million tokens of the large model
IN, OUT = 3_000, 500  # an invoice: its page images and the instructions with the schema, then the fields written
large = MONTH * (IN * READ + OUT * WRITTEN) / 1e6
SMALL = 0.0015  # assumed euros an invoice on Tallyford's own machines
small = MONTH * SMALL
UP = 15  # in 100 invoices sent up: new suppliers and low scores
both = small + MONTH * UP / 100 * (IN * READ + OUT * WRITTEN) / 1e6
assert (large, small, both) == (16_500, 1_500, 3_975)
# The other side: 2 more fields in 100 sent to a person cost 1M × 12 × 2/100 × €0.10 = €24,000 a month.
assert round(MONTH * 12 * 2 / 100 * 0.10) == 24_000

still(
    "Assumed prices: €16,500 a month for the large model, €1,500 small, €3,975 with hard ones up.",
    column(
        bars(
            ("large on all", large, f"€{large:,.0f}", "server"),
            ("small on all", small, f"€{small:,.0f}", "server"),
            ("small, 15 in 100 up", both, f"€{both:,.0f}", "server", "now"),
        ),
        title="The model's cost a month",
    ),
)
