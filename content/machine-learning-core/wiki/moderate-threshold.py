"""One threshold for each harm at Pebblepost. With the same model quality, the rarer harm gets the lower precision;
and the cost of a miss, counted in reviews, says from which chance a person should look."""

from visuals import column, records, still

FINDS, FLAGS = 0.9, 0.001  # assumed: the model finds 9 harmful posts in 10 and flags 1 harmless post in 1,000
RATES = [("spam", 1 / 100), ("harassment", 1 / 1_000), ("threat", 1 / 20_000)]


def precision(rate):
    found = FINDS * rate
    return found / (found + FLAGS * (1 - rate))


PRECISIONS = [round(100 * precision(r), 1) for _, r in RATES]
assert PRECISIONS == [90.1, 47.4, 4.3]

# Assumed: what a missed post of each harm costs, counted in reviews of 30 s. A person looks when the chance of harm
# times that cost is more than one review: from a chance of 1 ÷ the cost.
MISS = [("spam", 2), ("scam", 10), ("harassment", 5), ("violence", 20), ("threat", 100)]
LOOK = [round(1 / cost, 2) for _, cost in MISS]
assert LOOK == [0.5, 0.1, 0.2, 0.05, 0.01]

still(
    "Spam's precision is 90.1%, threats' 4.3%; the costlier a miss, the lower the chance a person looks from.",
    column(
        records(
            ["harm", "rate", "precision"],
            [[name, f"1 in {round(1 / r):,}", f"{p}%"] for (name, r), p in zip(RATES, PRECISIONS)],
            focus="precision",
            now=2,
        ),
        title="Finds 9 in 10, flags 1 in 1,000",
    ),
    column(
        records(
            ["harm", "a miss", "look from"],
            [[name, f"{cost} reviews", look] for (name, cost), look in zip(MISS, LOOK)],
            focus="look from",
            now=2,
        ),
        title="Assumed costs, in reviews",
    ),
)
