"""Pebblepost's review queue, ordered by expected harm: views to come if left up × chance × the cost of a miss, the same
costs in reviews as the thresholds of moderate-threshold.py. Four waiting posts."""

from visuals import column, records, still

# Assumed: views to come if the post were left up (another model's guess; while it waits it is kept out of feeds, so
# it gets only those from search and profiles), the chance from the harm's model, and the cost of a miss in reviews.
MISS = {"spam": 2, "scam": 10, "harassment": 5, "threat": 100}  # as in moderate-threshold.py
WAITING = [
    ("spam", 800, 0.9, MISS["spam"]),
    ("threat", 200, 0.3, MISS["threat"]),
    ("7746 scam", 2_000, 0.62, MISS["scam"]),
    ("harassment", 5_000, 0.6, MISS["harassment"]),
]


def harm(views, chance, cost):
    return round(views * chance * cost)


ORDER = sorted(WAITING, key=lambda w: -harm(*w[1:]))
assert [harm(*w[1:]) for w in ORDER] == [15_000, 12_400, 6_000, 1_440]
assert [w[0] for w in ORDER] == ["harassment", "7746 scam", "threat", "spam"]

still(
    "Harassment that 5,000 more would see comes first, post 7746 second, the threat third, spam last.",
    column(
        records(
            ["post", "worked out", "harm"],
            [[name, f"{views:,}×{chance}×{cost}", f"{harm(views, chance, cost):,}"] for name, views, chance, cost in ORDER],
            focus="harm",
            now=1,
        ),
        title="Views to come × chance × cost of a miss",
    ),
)
