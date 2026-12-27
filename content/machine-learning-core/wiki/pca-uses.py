"""What PCA gives and what it takes away, measured on 1,000 subscribers the directions were not found on."""

import math
import random

from visuals import column, records, still

TASTES = [2.4, 2.0, 1.7, 1.4, 1.1]  # the strength of each of 5 tastes (assumed): veggie, quick, family, spicy, fish


def subscribers(seed, n):
    """n made-up subscribers: how often each of 50 kinds of dish was ordered in 12 weeks. Dishes 1-10 are veggie,
    11-20 quick, 21-30 family, 31-40 spicy, 41-50 fish; a subscriber's 5 tastes lift their own 10 dishes (and
    a little the others), plus noise. The chance of cancelling depends on the spicy taste: about 1 in 10 over all."""
    load_rng = random.Random(5)
    load = [[(1 + 0.3 * load_rng.gauss(0, 1)) if d // 10 == t else 0.25 * load_rng.gauss(0, 1) for d in range(50)] for t in range(5)]
    rng = random.Random(seed)
    rows, cancels, signals = [], [], []
    for _ in range(n):
        taste = [rng.gauss(0, 1) for _ in range(5)]
        signal = [5 + sum(TASTES[t] * taste[t] * load[t][d] for t in range(5)) for d in range(50)]
        signals.append(signal)
        rows.append([max(0, round(s + rng.gauss(0, 1))) for s in signal])
        cancels.append(rng.random() < 1 / (1 + math.exp(2.6 - 1.2 * taste[3])))
    return rows, cancels, signals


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



fit, _, _ = subscribers(1, 400)
mean = [sum(c) / 400 for c in zip(*fit)]
spread = [math.sqrt(sum((v - m) ** 2 for v in c) / 400) for c, m in zip(zip(*fit), mean)]
scale = lambda rows: [[(v - m) / s for v, m, s in zip(r, mean, spread)] for r in rows]
found = first_directions(scale(fit), 5)
others, cancels, signals = subscribers(2, 1000)
held = scale(others)


def rebuilt(z):
    """The 50 counts from the 5 scores: mean plus spread times the scores times the directions."""
    scores = [sum(a * b for a, b in zip(z, v)) for _, v in found]
    return [m + s * sum(c * v[d] for c, (_, v) in zip(scores, found)) for d, (m, s) in enumerate(zip(mean, spread))]


def miss(a, b):
    return math.sqrt(sum((x - y) ** 2 for r, t in zip(a, b) for x, y in zip(r, t)) / (50 * len(a)))


raw_error = miss(others, signals)  # the counts against the same subscribers without the noise
kept_error = miss([rebuilt(z) for z in held], signals)
assert (round(raw_error, 2), round(kept_error, 2)) == (1.05, 0.4)
weights = [abs(v) for v in found[0][1]]
assert min(weights) > 0 and round(max(weights), 2) == 0.25  # the first direction gives every dish a weight, none larger than 0.25


def area_under(scores, cancelled):
    yes = [s for s, c in zip(scores, cancelled) if c]
    no = [s for s, c in zip(scores, cancelled) if not c]
    return sum((a > b) + 0.5 * (a == b) for a in yes for b in no) / (len(yes) * len(no))


by = [max(a, 1 - a) for a in (area_under([sum(x * y for x, y in zip(r, v)) for r in held], cancels) for _, v in found)]
assert [round(by[0], 2), round(by[3], 2)] == [0.55, 0.71] and round(100 * found[3][0] / 50, 2) == 12.31
assert 50 // 5 == 10  # 5 products for a distance instead of 50

still(
    "What 5 directions of the 50 columns give, and what they take away, on 1,000 subscribers the directions were not found on. The data are made up, so their counts without noise are known.",
    column(
        records(["gain", "how much"], [["speed", "5 products, not 50"], ["less noise", "error 1.05 → 0.40"], ["a picture", "2 numbers to plot"]]),
        title="What it gives",
        note="Error: root mean squared miss, in dishes, against the counts without noise.",
    ),
    column(
        records(["lost", "how much"], [["names", "50 dishes in each"], ["a label", "4th: 12.31% of variance"], ["the rest", "error stays 0.40"]]),
        title="What it takes away",
        note="Each direction has a weight, at most 0.25, for every dish.",
    ),
)
