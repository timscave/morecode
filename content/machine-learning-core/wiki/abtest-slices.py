"""The same A/B test as abtest-split, by slice: better on average, worse for new renters."""

import math
import random

from visuals import column, records, still

RATES = {"A": {"returning": 0.110, "new": 0.060}, "B": {"returning": 0.118, "new": 0.053}}
NEW = 0.2
RENTERS = 500_000


def run(seed):
    """The week of abtest-split, renter by renter, with the same seed."""
    rng = random.Random(seed)
    counts = {(g, s): [0, 0] for g in "AB" for s in ("returning", "new")}
    for _ in range(RENTERS):
        kind = "new" if rng.random() < NEW else "returning"
        group = "A" if rng.random() < 0.5 else "B"
        seen = counts[(group, kind)]
        seen[0] += 1
        seen[1] += rng.random() < RATES[group][kind]
    return counts


def gap(counts, kinds):
    n_a, n_b = (sum(counts[(g, k)][0] for k in kinds) for g in "AB")
    p_a, p_b = (sum(counts[(g, k)][1] for k in kinds) / n for g, n in zip("AB", (n_a, n_b)))
    spread = math.sqrt(p_a * (1 - p_a) / n_a + p_b * (1 - p_b) / n_b)
    return n_a, n_b, 100 * p_a, 100 * p_b, 100 * (p_b - p_a), 100 * 1.96 * spread


counts = run(1)
SLICES = {"all renters": ("returning", "new"), "returning": ("returning",), "new": ("new",)}
found = {name: gap(counts, kinds) for name, kinds in SLICES.items()}
assert [round(found[n][4], 2) for n in SLICES] == [0.47, 0.79, -0.79]
assert [round(found[n][5], 2) for n in SLICES] == [0.17, 0.2, 0.29]
assert found["new"][4] + found["new"][5] < 0  # the whole interval of new renters is below 0


def signed(v):
    return f"{v:+.2f}".replace("-", "−")


still(
    "B books more on average, +0.47 points, but fewer of the new renters, −0.79: a fifth of renters, worse off.",
    column(
        records(["slice", "A", "B"], [[name, f"{p_a:.1f}%", f"{p_b:.1f}%"] for name, (n_a, n_b, p_a, p_b, d, h) in found.items()]),
        title="Booking rates",
        note="250,000 renters a group",
    ),
    column(
        records(["slice", "B − A"], [[name, f"{signed(d)} ± {h:.2f}"] for name, (n_a, n_b, p_a, p_b, d, h) in found.items()], focus="B − A", now=2),
        title="The gap, 95% range",
        note="in points",
    ),
)
