"""Eight million pages, each sent by its hash to a row of a fixed table of vectors. A bigger table shares fewer rows and
weighs more."""

from visuals import column, records, still

PAGES = 8_000_000  # different pages with an ad in the last 30 days (assumed)
NUMBERS, BYTES = 16, 4  # a vector of 16 numbers of 4 bytes in each row


def shared(rows):
    """The chance that a page's row also holds another page: 1 − (1 − 1/rows)^(pages − 1), for a hash that spreads
    them evenly."""
    return 1 - (1 - 1 / rows) ** (PAGES - 1)


SIZES = [2**22, 2**24, 2**26, 2**28]
ROWS = [[f"{r:,}", f"{100 * shared(r):.1f}%", f"{r * NUMBERS * BYTES / 1e9:.2f} GB"] for r in SIZES]
assert ROWS == [
    ["4,194,304", "85.2%", "0.27 GB"],
    ["16,777,216", "37.9%", "1.07 GB"],
    ["67,108,864", "11.2%", "4.29 GB"],
    ["268,435,456", "2.9%", "17.18 GB"],
]

still(
    "8 million pages in 67 million rows: 11.2% share their row, and the table weighs 4.29 GB.",
    column(
        records(["table rows", "shared", "16 numbers"], ROWS, now=2, focus="shared"),
        title="8 million pages, hashed",
    ),
)
