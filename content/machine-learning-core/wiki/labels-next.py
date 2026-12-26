"""Which 500 of 10,000 return photos a person should label: at random, the model's surest, or
those it is least sure of (uncertainty sampling)."""

import random

from visuals import column, records, still

PHOTOS, BUDGET = 10_000, 500  # return photos of a day, and how many people can label


def day(seed):
    """A day of photos: the photo model's probability of damage for each, and whether it is."""
    rng = random.Random(seed)
    scores = [rng.betavariate(0.5, 20) if rng.random() < 0.9 else rng.random() for _ in range(PHOTOS)]
    damaged = [rng.random() < s for s in scores]  # assumed: the model's probabilities are right
    return rng, scores, damaged


def picks(seed):
    rng, scores, damaged = day(seed)
    every = range(PHOTOS)
    chosen = {
        "random": rng.sample(every, BUDGET),
        "surest": sorted(every, key=lambda i: -abs(scores[i] - 0.5))[:BUDGET],
        "unsure": sorted(every, key=lambda i: abs(scores[i] - 0.5))[:BUDGET],
    }
    found = {name: sum(damaged[i] for i in ids) for name, ids in chosen.items()}
    unsure = [scores[i] for i in chosen["unsure"]]
    return sum(damaged), found, min(unsure), max(unsure)


total, found, low, high = picks(672)
assert round(total, -2) == 700 and (round(low, 2), round(high, 2)) == (0.25, 0.75)
assert found == {"random": 29, "surest": 0, "unsure": 243}
# Not one seed's luck: the order is the same on other days.
for seed in range(20):
    other = picks(seed)[1]
    assert other["surest"] <= 2 < other["random"] < 60 < other["unsure"]


still(
    f"People label {BUDGET} of {PHOTOS:,} return photos a day. Those the model is least sure of ({low:.2f} to {high:.2f}) often teach it most.",
    column(
        records(
            ["which 500", "damaged", "teach"],
            [["at random", found["random"], "fair measure"], ["surest", found["surest"], "nothing new"], ["least sure", found["unsure"], "its mistakes"]],
            focus="teach",
            now=2,
        ),
        title="About 700 show damage, wear included",
    ),
)
