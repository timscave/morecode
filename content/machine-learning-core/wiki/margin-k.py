"""k = 1, the k chosen on validation rows, and k = all: where the nearest neighbors' vote draws the
line between cancels and stays, and how wrong each is on the training, validation and test rows."""

import math
import random
from collections import Counter
from itertools import accumulate

from visuals import line, plot, point, step

GROUPS = ("cancelled", "stayed")
AXES = ("weeks away, scaled", -1.5, 3), ("stars, scaled", -2, 2)
KS = [*range(1, 48, 2), 48]  # every odd k up to 47, and all 48 rows


def subscriber(rng):
    """One made-up subscriber: (weeks away, average stars), and 1 if they cancelled. The rule is assumed:
    the longer away and the lower the stars, the more cancel (about 1 in 3 here, not Potlark's 1 in 10)."""
    away, stars = rng.choices(range(9), [30, 20, 14, 10, 8, 6, 5, 4, 3])[0], round(rng.uniform(1, 5), 2)
    late, weeks = min(rng.randint(0, 3), rng.randint(0, 3)), rng.randint(1, 150)
    if away >= 5:
        p = 0.85 if stars < 3.5 else 0.45
    elif away >= 3:
        p = 0.7 if stars < 3 else 0.1
    else:
        p = 0.45 if stars < 2 else 0.04
    p += 0.15 * (late >= 2) + 0.1 * (6 < weeks <= 12)
    return (away, stars), int(rng.random() < p)


def draw(seed, n):
    rng = random.Random(seed)
    rows = [subscriber(rng) for _ in range(n)]
    return [x for x, _ in rows], [y for _, y in rows]


def scaler(rows):
    """Each column minus the mean of the training rows, over their spread."""
    mean = [sum(c) / len(rows) for c in zip(*rows)]
    spread = [math.sqrt(sum((v - m) ** 2 for v in c) / len(rows)) for c, m in zip(zip(*rows), mean)]
    return lambda xs: [tuple((v - m) / s for v, m, s in zip(x, mean, spread)) for x in xs]


def wrong_by_k(train, labels, rows, answers):
    """The share of `rows` wrong for each k: the majority of the k nearest training rows says cancels."""
    wrong = dict.fromkeys(KS, 0)
    for q, y in zip(rows, answers):
        order = sorted(range(len(train)), key=lambda i: math.dist(q, train[i]))
        cancels = [0, *accumulate(labels[i] for i in order)]
        for k in KS:
            wrong[k] += (2 * cancels[k] > k) != y
    return {k: n / len(rows) for k, n in wrong.items()}


def one_draw(seed):
    """48 training rows, 300 to validate and 300 to test, and the k with the fewest wrong on validation."""
    (x, y), (xv, yv), (xt, yt) = draw(seed, 48), draw(1000 + seed, 300), draw(2000 + seed, 300)
    scale = scaler(x)  # only the training rows set the scale
    train = scale(x)
    sets = [wrong_by_k(train, y, rows, ys) for rows, ys in ((train, y), (scale(xv), yv), (scale(xt), yt))]
    return train, y, *sets, min(KS, key=lambda k: (sets[1][k], k))


train, labels, on_train, on_valid, on_test, chosen = one_draw(35)
assert len(set(draw(35, 48)[0])) == 48 and sum(labels) == 17  # no two equal rows, so k = 1 is right on all 48
assert chosen == 11 and min(KS, key=lambda k: on_valid[k]) == 11
assert [round(on_train[k], 3) for k in (1, 11, 48)] == [0, 0.229, 0.354]
assert [round(on_valid[k], 3) for k in (1, 11, 48)] == [0.253, 0.19, 0.343]
assert round(on_test[11], 3) == 0.21 and round(on_test[1], 3) == 0.287 and round(on_test[48], 3) == 0.263
assert sorted(on_valid.values())[1] > on_valid[11]  # the lowest is alone

# Over 100 other draws of the three sets: which k validation picks, and the test error of k = 1, the k picked, all.
picked, worse_1, worse_all, test_1, test_picked, test_all = [], 0, 0, 0, 0, 0
for seed in range(100, 200):
    *_, valid, test, best = one_draw(seed)
    picked.append(best)
    worse_1 += test[1] > test[best]
    worse_all += test[48] > test[best]
    test_1, test_picked, test_all = test_1 + test[1], test_picked + test[best], test_all + test[48]
assert (worse_1, worse_all) == (88, 100)
assert [round(v / 100, 3) for v in (test_1, test_picked, test_all)] == [0.282, 0.226, 0.331]
assert sorted(Counter(picked).items())[:3] == [(1, 3), (3, 13), (5, 14)] and min(picked) == 1 and max(picked) == 39


def votes(k):
    """The boundary where the k nearest of the 48 stop having a majority of cancels: marching squares
    on a grid, each cell edge crossed once, joined into lines."""
    nx, ny = 60, 52
    (_, x0, x1), (_, y0, y1) = AXES
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    yes = [
        [2 * sum(labels[i] for i in sorted(range(48), key=lambda i: math.dist((x0 + a * dx, y0 + b * dy), train[i]))[:k]) > k for b in range(ny + 1)]
        for a in range(nx + 1)
    ]
    pieces = []
    for a in range(nx):
        for b in range(ny):
            c = (yes[a][b], yes[a + 1][b], yes[a + 1][b + 1], yes[a][b + 1])  # lower left, lower right, upper right, upper left
            low, right, high, left = (2 * a + 1, 2 * b), (2 * a + 2, 2 * b + 1), (2 * a + 1, 2 * b + 2), (2 * a, 2 * b + 1)
            if sum(c) in (1, 3):
                odd = c.index(sum(c) == 1)
                pieces.append([(left, low), (low, right), (right, high), (high, left)][odd])
            elif sum(c) == 2:
                if c[0] == c[1]:
                    pieces.append((left, right))
                elif c[0] == c[3]:
                    pieces.append((low, high))
                else:  # two opposite corners: the two cut off apart
                    pieces += [(left, high), (low, right)] if c[0] else [(left, low), (high, right)]
    ends = {}
    for p in pieces:
        for e in p:
            ends.setdefault(e, []).append(p)
    used, found = set(), []
    for p in pieces:
        if id(p) in used:
            continue
        used.add(id(p))
        path = [p[0], p[1]]
        for end in (-1, 0):
            while True:
                nxt = [q for q in ends[path[end]] if id(q) not in used]
                if not nxt:
                    break
                used.add(id(nxt[0]))
                other = nxt[0][1] if nxt[0][0] == path[end] else nxt[0][0]
                path.append(other) if end == -1 else path.insert(0, other)
        found.append([(x0 + a * dx / 2, y0 + b * dy / 2) for a, b in path])
    return found


def draw_k(k, mark=None):
    dots = [point(x, y, GROUPS[0] if c else GROUPS[1]) for (x, y), c in zip(train, labels)]
    return plot(*AXES, points=dots, lines=[line(path, mark=mark) for path in votes(k)], groups=GROUPS, equal=True)


step("k = 1: each training subscriber is its own nearest neighbor, so the line wraps every one. 0 of 48 wrong on the training rows, but 25.3% of 300 validation rows.", draw_k(1))
step("k = 11, the lowest of the 25 values tried: 19.0% of the 300 validation rows wrong, 22.9% on the 48 (11 of them). A smooth line, with the cancels inside.", draw_k(11, "now"))
step("k = all 48: the same 48 neighbors for everyone, so the vote is the majority, stays: no line. 35.4% wrong on the 48 (the 17 cancels) and 34.3% on validation.", draw_k(48))
