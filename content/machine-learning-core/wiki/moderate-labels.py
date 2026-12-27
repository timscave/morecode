"""Where Pebblepost's labels come from, how many a day, and what each sees. The counts are assumptions."""

from visuals import column, records, still

still(
    "Reviewers and reports see what was flagged, appeals see removals; only a random sample sees all.",
    column(
        records(
            ["labels from", "a day"],
            [["reviewers", "50,000"], ["user reports", "120,000"], ["appeals", "3,000"], ["random views", "14,000"]],
        ),
        title="How many",
    ),
    column(
        records(
            ["labels from", "sees"],
            [["reviewers", "what was flagged"], ["user reports", "fast, often wrong"], ["appeals", "removed posts only"], ["random views", "all, but few"]],
            now=3,
        ),
        title="What each sees",
    ),
)
