"""Likely is not true. A model gives the next token a share learned from text: after a fact seen
often, one token takes most of it; after a question about a tomato variety that no text describes
(“Leafline Gold”, made up for this lesson), the shares are spread over months, and the one picked
reads just as sure. Both prompts are drawn on one scale, 0 to 100%. The shares are made up."""

from visuals import bars, column, still

SEEN = [("␣frost", 88), ("␣cold", 7), ("␣slugs", 3), ("␣heat", 2)]
UNSEEN = [("␣July", 31), ("␣August", 28), ("␣June", 22), ("␣September", 19)]
assert sum(s for _, s in SEEN) == 100 and sum(s for _, s in UNSEEN) == 100

# One chart holds at most 6 bars: the seen prompt's first token and the rest together, then the 4 months.
ROWS = [
    ("“Basil is killed by” → ␣frost", SEEN[0][1], "now"),
    ("“Basil is killed by” → 3 others", sum(s for _, s in SEEN[1:]), None),
    *[(f"“Leafline Gold ripens in” → {name}", share, "now" if i == 0 else None) for i, (name, share) in enumerate(UNSEEN)],
]
assert [share for _, share, _ in ROWS] == [88, 12, 31, 28, 22, 19]
assert all(len(name) <= 48 for name, _, _ in ROWS)

still(
    "On one scale: “Basil is killed by” → ␣frost, 88%. “Leafline Gold ripens in” → ␣July, 31%, close to the others: a likely month, not a known one.",
    column(bars(*[(name, share, f"{share}%", None, mark) for name, share, mark in ROWS]), title="The next token, on one scale"),
)
