"""50 columns squeezed to k numbers and back: one subscriber's 50 dish counts, their scores on the first k
directions, and the counts rebuilt from them, with the error on 1,000 other subscribers for each k."""

import math
import random

from visuals import grid, matrix, step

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



fit, _ = subscribers(1, 400)
mean = [sum(c) / 400 for c in zip(*fit)]
spread = [math.sqrt(sum((v - m) ** 2 for v in c) / 400) for c, m in zip(zip(*fit), mean)]
scale = lambda rows: [[(v - m) / s for v, m, s in zip(r, mean, spread)] for r in rows]  # with the 400's mean and spread
found = first_directions(scale(fit), 10)
others, _ = subscribers(2, 1000)  # 1,000 others, never used to find the directions


def rebuilt(row, k):
    """The 50 counts from the first k scores of a row: the mean count, plus the scores times the directions, unscaled."""
    z = scale([row])[0]
    scores = [sum(a * b for a, b in zip(z, v)) for _, v in found[:k]]
    back = [sum(s * v[d] for s, (_, v) in zip(scores, found[:k])) for d in range(50)]
    return scores, [m + s * b for m, s, b in zip(mean, spread, back)]


def error(row, k):
    """The root of the mean squared difference, in dishes, between the 50 counts and those rebuilt."""
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(row, rebuilt(row, k)[1])) / 50)


def typical(k):
    """The root of the mean over the 1,000 others of the squared differences, in dishes."""
    return math.sqrt(sum(error(r, k) ** 2 for r in others) / 1000)


ks = [0, 1, 2, 5, 10]
off = {k: typical(k) for k in ks}
assert [round(off[k], 2) for k in ks] == [2.31, 2.02, 1.7, 1.0, 0.95]
# The subscriber shown: of the 1,000 others, the one whose error with 5 numbers is nearest the median.
middle = sorted(error(r, 5) for r in others)[500]
who = min(range(1000), key=lambda i: abs(error(others[i], 5) - middle))
row = others[who]
assert who == 23 and [round(error(row, k), 2) for k in ks] == [1.86, 1.19, 1.14, 0.99, 0.94]
assert max(abs(v) for v in rebuilt(row, 10)[0]) < 6 and max(row) <= 12

KINDS = ["veggie", "quick", "family", "spicy", "fish"]
scores_all = rebuilt(row, 10)[0]
reach = 6


def draw(k):
    scores, back = rebuilt(row, k)
    scores_row = [[round(v, 1) if i < k else None for i, v in enumerate(scores_all)]]
    return matrix(
        grid([row[i : i + 10] for i in range(0, 50, 10)], "ordered", rows=KINDS, cols=[str(j) for j in range(1, 11)], scale=(0, 12), digits=0),
        grid([scores_row[0][:5], scores_row[0][5:]], "scores (if kept)", rows=["1 to 5", "6 to 10"], scale=(-reach, reach), digits=1),
        grid([back[i : i + 10] for i in range(0, 50, 10)], "rebuilt", rows=KINDS, cols=[str(j) for j in range(1, 11)], scale=(0, 12), digits=0),
        signs="→→",
    )



def say(k, words, first=False):
    """The words, then the error: the first step says what it is (the root of the mean squared difference, in dishes)."""
    what = "Error is the root mean squared difference in dishes:" if first else "Error"
    return f"{words} {what} {off[k]:.2f} over 1,000 others, {error(row, k):.2f} here."


step(say(0, "Keep nothing: every count is its column's average.", True), draw(0))
step(say(1, "Keep 1 number, the first score: it moves the counts together."), draw(1))
step(say(2, "Keep 2 numbers."), draw(2))
step(say(5, "Keep 5 numbers, not 50. The counts carry 1 dish of noise, so about 1.0 is near the floor."), draw(5))
step(say(10, "Keep 10 numbers: the other 5 hold little but noise."), draw(10))
