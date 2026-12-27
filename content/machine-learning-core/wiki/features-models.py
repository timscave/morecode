"""Which kinds of model need their features on one scale, and which do not."""

from visuals import column, records, still

ROWS = [
    ("Linear, descent", "needs it", "one shared η"),
    ("Linear, L1 or L2", "needs it", "penalty reads w"),
    ("Neighbors", "needs it", "distances"),
    ("SVMs, k-means", "needs it", "distances"),
    ("Neural nets", "helps", "descent, one η"),
    ("Trees, boosting", "no need", "only the order"),
]
LAST = len(ROWS) - 1
still(
    "Distances and descent want one scale. Trees only compare with a cut, so only the order counts.",
    column(records(["model", "scaling"], [[m, v] for m, v, _ in ROWS], now=list(range(LAST)), done=LAST), title="Does it want scaling"),
    column(records(["model", "because"], [[m, why] for m, _, why in ROWS], now=list(range(LAST)), done=LAST), title="Why"),
)
