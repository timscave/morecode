"""What to ask before designing Pebblepost's moderation, and what to leave out."""

from visuals import column, records, still

still(
    "Settle which harms, in what, how fast and who decides; then what is left out, and why.",
    column(
        records(
            ["ask", "Pebblepost"],
            [["which harms?", "5, in the policy"], ["in what?", "text and photos"], ["how fast?", "before most views"], ["who decides?", "model and people"]],
        ),
        title="Ask first",
    ),
    column(
        records(
            ["left out", "why"],
            [["private messages", "other rules"], ["ads", "checked before"], ["legal requests", "a legal team"]],
        ),
        title="Say these are out",
    ),
)
