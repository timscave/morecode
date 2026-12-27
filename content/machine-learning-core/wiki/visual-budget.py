"""Settlewood's 200 ms for a photo search, split into parts that add up: the index searches only what is in stock, and
the 200 images it returns are ranked again with their full vectors before the page is made."""

from visuals import bars, column, still

PARTS = [
    ("network", 40, "phone"),
    ("find, crop", 30, "server"),
    ("embedding", 40, "server"),
    ("index, in stock", 40, "database"),
    ("rank again, page", 30, "table"),
    ("to spare", 20, "clock"),
]
assert sum(ms for _, ms, _ in PARTS) == 200  # assumed: from the photo leaving the phone to the results on it

still(
    "Assumed: 40 + 30 + 40 + 40 + 30 ms, and 20 to spare for the slow ones: 200 ms.",
    column(bars(*[(name, ms, f"{ms} ms", icon, "now" if name.startswith("index") else None) for name, ms, icon in PARTS]), title="One photo search's 200 ms"),
)
