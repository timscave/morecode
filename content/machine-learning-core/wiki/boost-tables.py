"""For a table of rows and columns, boosted trees are often the first thing to try: a short list of
what to try first on which data, with the conditions."""

from visuals import column, records, still

COLS = ["the data", "try first"]
ROWS = [
    ["table, medium", "boosted trees"],
    ["table, few rows", "simple model"],
    ["image, sound, text", "a network"],
    ["table, very large", "trees, network"],
    ["to be explained", "tree, logistic"],
]
assert all(len(a) + len(b) + 2 <= 36 for a, b in ROWS)

still(
    "A first try, not a rule: what to start with on each kind of data, then compare on validation data.",
    column(records(COLS, ROWS, focus="try first", now=0), title="what to try first"),
)
