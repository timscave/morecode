"""The kinds of file Tallyford receives, how many of each, and how each is read. The shares are assumptions."""

from visuals import column, records, still

KINDS = [("text PDF", 60, "its text"), ("scan", 25, "an image"), ("phone photo", 10, "straightened"), ("e-invoice", 5, "data")]
assert sum(share for _, share, _ in KINDS) == 100

still(
    "Assumed: 6 files in 10 have a text layer, 1 in 10 is a photo, 1 in 20 an e-invoice: no model.",
    column(
        records(["file", "in 100", "read as"], [[k, n, how] for k, n, how in KINDS], focus="read as", now=1),
        title="What arrives",
    ),
    column(
        records(["also", "so"], [["several pages", "lines run on"], ["several invoices", "split first"]]),
        title="Within a file",
    ),
)
