"""How much of the variance each direction keeps, for 400 subscribers with 50 columns of dish counts (made up
from 5 tastes), and how well each direction tells who cancels, on 1,000 other subscribers."""

import math
import random

from visuals import bars, column, still

TASTES = [2.4, 2.0, 1.7, 1.4, 1.1]  # the strength of each of 5 tastes (assumed): veggie, quick, family, spicy, fish


def subscribers(seed, n):
    """n made-up subscribers: how often each of 50 kinds of dish was ordered in 12 weeks. Dishes 1-10 are veggie,
    11-20 quick, 21-30 family, 31-40 spicy, 41-50 fish; a subscriber's 5 tastes lift their own 10 dishes (and
    a little the others), plus noise. The chance of cancelling depends on the spicy taste: about 1 in 10 over all."""
    load_rng = random.Random(5)
    load = [[(1 + 0.3 * load_rng.gauss(0, 1)) if d // 10 == t else 0.25 * load_rng.gauss(0, 1) for d in range(50)] for t in range(5)]
    rng = random.Random(seed)
    rows, cancels = [], []
    for _ in range(n):
        taste = [rng.gauss(0, 1) for _ in range(5)]
        rows.append([max(0, round(5 + sum(TASTES[t] * taste[t] * load[t][d] for t in range(5)) + rng.gauss(0, 1))) for d in range(50)])
        cancels.append(rng.random() < 1 / (1 + math.exp(2.6 - 1.2 * taste[3])))
    return rows, cancels


def first_directions(rows, count):
    """The first `count` directions of the columns scaled by their mean and spread: the strongest one at a time
    by repeated multiplication with the table of covariances (power iteration), then taken out of the table."""
    n = len(rows)
    cov = [[sum(r[a] * r[b] for r in rows) / n for b in range(50)] for a in range(50)]
    found = []
    for k in range(count):
        v = [1.0 + 0.01 * ((a * 7 + k * 3) % 11) for a in range(50)]
        for _ in range(500):
            w = [sum(cov[a][b] * v[b] for b in range(50)) for a in range(50)]
            norm = math.sqrt(sum(x * x for x in w))
            w = [x / norm for x in w]
            done = max(abs(p - q) for p, q in zip(v, w)) < 1e-12
            v = w
            if done:
                break
        spread = sum(v[a] * sum(cov[a][b] * v[b] for b in range(50)) for a in range(50))
        found.append((spread, v))
        cov = [[cov[a][b] - spread * v[a] * v[b] for b in range(50)] for a in range(50)]
    return found


def area_under(scores, cancels):
    """The chance that a subscriber who cancelled scores above one who did not: 0.5 is a coin, 1 is perfect."""
    yes = [s for s, c in zip(scores, cancels) if c]
    no = [s for s, c in zip(scores, cancels) if not c]
    return sum((a > b) + 0.5 * (a == b) for a in yes for b in no) / (len(yes) * len(no))


fit, _ = subscribers(1, 400)
mean = [sum(c) / 400 for c in zip(*fit)]
spread = [math.sqrt(sum((v - m) ** 2 for v in c) / 400) for c, m in zip(zip(*fit), mean)]
scale = lambda rows: [[(v - m) / s for v, m, s in zip(r, mean, spread)] for r in rows]  # with the 400's mean and spread
found = first_directions(scale(fit), 8)
share = [s / 50 for s, _ in found]  # 50 columns, each of variance 1: the whole variance is 50
assert [round(100 * v, 2) for v in share] == [20.33, 19.13, 17.96, 12.31, 7.54, 1.26, 1.18, 1.13]
assert round(100 * sum(share[:5]), 2) == round(sum(round(100 * v, 2) for v in share[:5]), 2) == 77.27

# Which direction says most about who cancels, on 1,000 other subscribers (their cancels were never used).
others, cancels = subscribers(2, 1000)
held = scale(others)
by = [max(a, 1 - a) for a in (area_under([sum(x * y for x, y in zip(r, v)) for r in held], cancels) for _, v in found)]  # the sign of a direction is arbitrary
best = max(range(8), key=by.__getitem__)
assert best == 3 and [round(by[k], 2) for k in (0, 3)] == [0.55, 0.71] and sum(cancels) == 101

still(
    "The first 5 directions of 50 columns keep 77.27% of the variance, the 6th 1.26% and the rest about as little. The 4th, ringed, keeps 12.31% but tells best who cancels: 0.71, against 0.55 for the 1st (1,000 others).",
    column(
        bars(*[(f"{k + 1}", 100 * share[k], f"{100 * share[k]:.2f}%", None, "now" if k == best else None) for k in range(6)]),
        title="Variance each direction keeps",
        note="400 subscribers; the share of 50 columns, each scaled to a variance of 1.",
    ),
)
