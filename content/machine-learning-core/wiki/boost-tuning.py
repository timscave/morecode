"""Which settings of a boosted model to tune, in a common order, and what each one does."""

from visuals import column, records, still

COLS = ["setting", "what it does"]
ROWS = [
    ["1 trees", "early stopping"],
    ["2 depth, leaves", "size of one tree"],
    ["3 smallest leaf", "rows in a leaf"],
    ["4 sampling", "rows, columns"],
    ["5 penalties", "λ, cost per leaf"],
    ["6 rate", "lower, more trees"],
]
assert all(len(a) + len(b) + 2 <= 36 for a, b in ROWS), [len(a) + len(b) + 2 for a, b in ROWS]

still(
    "A common order for the settings of a boosted model: choose each on validation data, test once at the end.",
    column(records(COLS, ROWS, focus="setting"), title="what to tune, in this order"),
)
