"""A still drawing: the three steps of the share of a category."""

from visuals import column, records, still

REVENUE = [("coffee", "Espresso", 6.6), ("coffee", "Flat White", 7.6), ("bakery", "Croissant", 7.5), ("bakery", "Rye Loaf", 5.5)]
totals = {c: round(sum(r for k, _, r in REVENUE if k == c), 2) for c in ("coffee", "bakery")}
assert totals == {"coffee": 14.2, "bakery": 13.0}
still(
    "Each step has a name, and reads the steps before it.",
    column(records(["name", "revenue"], [[n, f"{r:.2f}"] for _, n, r in REVENUE]), title="product_revenue"),
    column(records(["category", "revenue"], [[c, f"{t:.2f}"] for c, t in totals.items()]), title="category_revenue", note="Made from the first step."),
    column(
        records(["name", "share"], [[n, f"{100 * r / totals[c]:.1f}"] for c, n, r in REVENUE], done=range(4)),
        title="The last query",
        note="Uses both.",
    ),
)
