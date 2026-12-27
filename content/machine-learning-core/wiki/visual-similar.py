"""What "similar" can mean for a photo search at Settlewood, where the pairs to learn each one come from, and what each
costs."""

from visuals import column, records, still

still(
    "Ask which similar is meant. Settlewood shows the same product first, then the same style.",
    column(
        records(
            ["similar", "pairs from"],
            [["same product", "its own photos"], ["same style", "people's labels"], ["bought after", "clicks, orders"]],
            now=0,
        ),
        title="What similar can mean",
    ),
    column(
        records(
            ["similar", "costs"],
            [["same product", "empty if not sold"], ["same style", "hand labels"], ["bought after", "repeats its picks"]],
            now=0,
        ),
        title="What each costs",
    ),
)
