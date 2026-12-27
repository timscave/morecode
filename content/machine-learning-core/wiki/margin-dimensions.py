"""How far the nearest and the farthest of 150 subscribers are from one, as the number of columns grows:
with independent columns they get alike; with columns that move together, much less so."""

import math
import random

from visuals import column, line, plot, still

DIMS = [2, 5, 10, 15, 20, 30, 40, 50]
TASTES = 5  # hidden tastes that move the columns together (assumed)


def subscribers(rng, n, d, together):
    """n rows of d columns, each scaled with its own mean and spread. Independent: every column is its own
    draw. Together: every column is a mix of 5 hidden tastes plus noise (all made up)."""
    if not together:
        rows = [[rng.gauss(0, 1) for _ in range(d)] for _ in range(n)]
    else:
        weights = [[rng.gauss(0, 1) for _ in range(TASTES)] for _ in range(d)]
        rows = []
        for _ in range(n):
            taste = [rng.gauss(0, 1) for _ in range(TASTES)]
            rows.append([sum(w * t for w, t in zip(ws, taste)) + rng.gauss(0, 0.7) for ws in weights])
    mean = [sum(c) / n for c in zip(*rows)]
    spread = [math.sqrt(sum((v - m) ** 2 for v in c) / n) for c, m in zip(zip(*rows), mean)]
    return [[(v - m) / s for v, m, s in zip(r, mean, spread)] for r in rows]


def contrast(d, together, sets=10, queries=20, others=150):
    """The mean of (distance to the nearest) ÷ (distance to the farthest) of 150 others, for 20 subscribers
    in each of 10 samples. 1 would be all at one distance."""
    rng = random.Random(d + 1000 * together)
    total = 0
    for _ in range(sets):
        rows = subscribers(rng, queries + others, d, together)
        for q in rows[:queries]:
            far = [math.dist(q, r) for r in rows[queries:]]
            total += min(far) / max(far)
    return total / (sets * queries)


apart = [contrast(d, False) for d in DIMS]
moving = [contrast(d, True) for d in DIMS]
assert [round(v, 2) for v in apart] == [0.05, 0.19, 0.33, 0.41, 0.48, 0.54, 0.59, 0.63] and apart[0] < 0.05  # 0.046; 30 samples give 0.045
assert [round(v, 2) for v in moving] == [0.04, 0.15, 0.2, 0.23, 0.25, 0.25, 0.27, 0.26]
assert all(a < b for a, b in zip(apart, apart[1:]))  # alike more and more, with each step in columns

still(
    "Nearest ÷ farthest distance: independent columns, under 0.05 at 2 and 0.63 at 50; moving together, 0.04 and 0.26.",
    column(
        plot(
            ("columns", 0, 50),
            ("nearest ÷ farthest", 0, 1),
            lines=[line(list(zip(DIMS, apart)), name="independent"), line(list(zip(DIMS, moving)), name="together")],
        ),
        title="Mean of 200 subscribers, 150 others each",
        note="1 means every other subscriber is as far as the nearest.",
    ),
)
