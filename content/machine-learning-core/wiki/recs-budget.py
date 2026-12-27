"""Clipmere's 200 ms for a home page, split into parts that add up."""

from visuals import bars, column, still

PARTS = [("network", 40, "phone"), ("4 sources", 40, "database"), ("features", 30, "table"), ("ranking", 60, "server"), ("last step", 10, "shield"), ("to spare", 20, "clock")]
assert sum(ms for _, ms, _ in PARTS) == 200  # assumed; the sources run side by side, so theirs is the slowest one's

still(
    "Assumed: 40 + 40 + 30 + 60 + 10 ms, and 20 to spare: 200 ms. The 4 sources run side by side.",
    column(bars(*[(name, ms, f"{ms} ms", icon, "now" if name == "ranking" else None) for name, ms, icon in PARTS]), title="One home page's 200 ms"),
)
