"""Likely is not true. A model gives the next token a share learned from text: after a fact seen
often, one token takes most of it; after a question about a tomato variety that no text describes
(“Leafline Gold”, made up for this lesson), the shares are spread over months, and the one picked
reads just as sure. The shares are made up."""

from visuals import bars, column, still

SEEN = [("␣frost", 88), ("␣cold", 7), ("␣slugs", 3), ("␣heat", 2)]
UNSEEN = [("␣July", 31), ("␣August", 28), ("␣June", 22), ("␣September", 19)]
assert sum(s for _, s in SEEN) == 100 and sum(s for _, s in UNSEEN) == 100


def picture(shares):
    return bars(*[(name, share, f"{share}%", None, "now" if i == 0 else None) for i, (name, share) in enumerate(shares)])


still(
    "“Basil is killed by” → ␣frost, 88%. “Leafline Gold tomatoes ripen in” → ␣July, 31%: a likely month, not a known one.",
    column(picture(SEEN), title="Basil is killed by …", note="often in its training text"),
    column(picture(UNSEEN), title="Leafline Gold ripens in …", note="a variety no text describes"),
)
