"""One rental in 1,000 goes bad. Weights and sampling change the probability a model gives; a
threshold changes only which probabilities lead to a decline."""

import random

from visuals import column, records, still

RENTALS, BAD = 1_000_000, 1_000  # 100 days of rentals, 1 in 1,000 bad
# The rentals like one renter's: 20,000 of them, 200 bad. A model that fits them well says 1 in 100.
LIKE, LIKE_BAD = 20_000, 200
LIKE_GOOD = LIKE - LIKE_BAD
K = 10  # the weight of a bad rental, or 1 good rental kept in K

plain = LIKE_BAD / LIKE
weighted = K * LIKE_BAD / (K * LIKE_BAD + LIKE_GOOD)
rng = random.Random(672)
kept = sum(rng.random() < 1 / K for _ in range(LIKE_GOOD))
sampled = LIKE_BAD / (LIKE_BAD + kept)
assert plain == 0.01 and round(weighted, 3) == 0.092 and round(sampled, 2) == 0.09


def corrected(q):
    """Back from a model trained with K times the bad rentals' share to the real probability."""
    return q / (q + (1 - q) * K)


assert round(corrected(weighted), 6) == plain and round(corrected(sampled), 3) == 0.010
# A model that declines nobody is right on 999 rentals in 1,000.
assert (RENTALS - BAD) / RENTALS == 0.999

still(
    "For a renter who goes bad 1 time in 100, a weight or a sample makes the model say 0.09. A threshold leaves 0.01.",
    column(
        records(
            ["change", "bad : good"],
            [["nothing", "1k : 999k"], [f"bad × {K}", "10k : 999k"], [f"1 good in {K}", "1k : 100k"], ["threshold", "1k : 999k"]],
        ),
        title="What training sees",
        note="100 days, 1 in 1,000 bad",
    ),
    column(
        records(
            ["change", "says", "use it"],
            [["nothing", f"{plain:.2f}", "as it is"], [f"bad × {K}", f"{weighted:.2f}", "correct back"], [f"1 good in {K}", f"{sampled:.2f}", "correct back"], ["threshold", f"{plain:.2f}", "as it is"]],
            focus="says",
        ),
        title="What the model says",
        note="threshold: decline from 0.005",
    ),
)
