"""The model's cost a month for a million invoices: a large model on every invoice, a small one taught by it, and the
small one with the hard 15 in 100 sent up to the large one. The prices are assumptions: the large model in a batch,
at half its price, as the invoices are read overnight; the small one on Tallyford's own machines, with no discount."""

from visuals import bars, column, still

MONTH = 1_000_000
READ, WRITTEN = 1.5, 7.5  # assumed euros a million tokens of the large model in a batch, half of 3 and 15
IN, OUT = 3_000, 500  # an invoice: its page images and the instructions with the schema, then the fields written
large = MONTH * (IN * READ + OUT * WRITTEN) / 1e6
SMALL = 0.0015  # assumed euros an invoice on Tallyford's own machines
small = MONTH * SMALL
UP = 15  # in 100 invoices sent up: new suppliers and low scores
both = small + MONTH * UP / 100 * (IN * READ + OUT * WRITTEN) / 1e6
assert (large, small, both) == (8_250, 1_500, 2_737.50) and large - both == 5_512.50
# The other side: each more field in 100 sent to a person costs 1M × 12 × 1/100 × €0.10 = €12,000 a month, so 0.46
# more in 100 cancels the saving.
extra = MONTH * 12 / 100 * 0.10
assert round(extra) == 12_000 and round((large - both) / extra, 2) == 0.46

still(
    "Assumed batch prices a month: €8,250 large, €1,500 small, €2,740 small with hard ones up.",
    column(
        bars(
            ("large on all", large, f"€{large:,.0f}", "server"),
            ("small on all", small, f"€{small:,.0f}", "server"),
            ("small, 15 in 100 up", both, f"€{round(both, -1):,.0f}", "server", "now"),
        ),
        title="The model's cost a month",
    ),
)
