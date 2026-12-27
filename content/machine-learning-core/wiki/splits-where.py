"""Where to look when a score is too good: what each sign points to."""

from visuals import column, records, still

ROWS = [
    ["one feature wins", "known at use?"],
    ["random beats date", "later days in?"],
    ["drops by seller", "same seller in?"],
    ["an average used", "training only?"],
    ["best of many", "chosen on test?"],
]
assert max(len(a) for a, _ in ROWS) + max(len(b) for _, b in ROWS) + 2 <= 36  # fits a narrow page

still(
    "A score that is too good has a few usual causes. Each sign points to a question about the split or the features.",
    column(records(["sign", "ask"], ROWS, focus="ask")),
)
