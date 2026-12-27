"""Paywren's 100 ms, split into parts that add up."""

from visuals import bars, column, still

PARTS = [("network", 30, "phone"), ("features", 20, "database"), ("model", 15, "server"), ("rules", 10, "shield"), ("log", 5, "file"), ("to spare", 20, "clock")]
assert sum(ms for _, ms, _ in PARTS) == 100  # assumed: from the shop's request arriving to the answer leaving

still(
    "Assumed: 30 + 20 + 15 + 10 + 5 ms, and 20 to spare for the slow ones: 100 ms.",
    column(bars(*[(name, ms, f"{ms} ms", icon, "now" if name == "model" else None) for name, ms, icon in PARTS]), title="One payment's 100 ms"),
)
