"""Bidnook's 100 ms for an ad, split into parts that add up."""

from visuals import bars, column, still

PARTS = [("network", 40, "phone"), ("targeting", 15, "shield"), ("features", 15, "table"), ("model", 10, "server"), ("auction, log", 10, "key"), ("to spare", 10, "clock")]
assert sum(ms for _, ms, _ in PARTS) == 100  # assumed: from the site's request arriving to the answer leaving

still(
    "Assumed: 40 + 15 + 15 + 10 + 10 ms, and 10 to spare: 100 ms. The model scores 25 ads at once.",
    column(bars(*[(name, ms, f"{ms} ms", icon, "now" if name == "model" else None) for name, ms, icon in PARTS]), title="One ad's 100 ms"),
)
