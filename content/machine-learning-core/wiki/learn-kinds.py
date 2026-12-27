"""Three kinds of learning: what each is given and what it gives back, on Cranklet."""

from visuals import column, records, still

KINDS = [
    ("Supervised", "bikes + prices", "a price"),
    ("Unsupervised", "listings alone", "groups of alike"),
    ("Reinforcement", "only a reward", "what to try"),
]
still(
    "Supervised learning has an answer for each example, unsupervised none, reinforcement only a reward.",
    column(records(["kind", "is given"], [[k, given] for k, given, _ in KINDS], now=0), title="What it is given"),
    column(records(["kind", "gives back"], [[k, gives] for k, _, gives in KINDS], now=0), title="What it gives back"),
)
