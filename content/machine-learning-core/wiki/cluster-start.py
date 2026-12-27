"""Where k-means starts decides where it ends: three random subscribers as the first centers can end
in a worse place, and k-means++ spreads the first centers by squared distance."""

import math
import random
from collections import Counter

from visuals import plot, point, step

GROUPS = ("group 1", "group 2", "group 3")
AXES = ("veggie share, scaled", -2, 2.5), ("cooking time, scaled", -2, 2.5)


def subscribers(seed):
    """The 48 subscribers of cluster-kmeans: 3 kinds of cooks, 16 each."""
    rng = random.Random(seed)
    kinds = [((0.15, 25), (0.08, 4)), ((0.8, 38), (0.08, 4)), ((0.4, 55), (0.12, 7))]
    return [
        (round(min(max(rng.gauss(m[0], s[0]), 0.02), 0.98), 2), round(rng.gauss(m[1], s[1]), 1)) for m, s in kinds for _ in range(16)
    ]


raw = subscribers(11)
mean = [sum(c) / 48 for c in zip(*raw)]
spread = [math.sqrt(sum((v - m) ** 2 for v in c) / 48) for c, m in zip(zip(*raw), mean)]
rows = [tuple((v - m) / s for v, m, s in zip(r, mean, spread)) for r in raw]


def nearest(row, centers):
    return min(range(len(centers)), key=lambda k: (math.dist(row, centers[k]), k))


def inertia(centers, groups):
    return sum(math.dist(r, centers[g]) ** 2 for r, g in zip(rows, groups))


def k_means(centers):
    """The centers and groups where no subscriber changes group any more, and how many times the centers moved."""
    groups, moves = None, 0
    while True:
        now = [nearest(r, centers) for r in rows]
        if now == groups:
            return centers, groups, moves
        groups, moves = now, moves + 1
        groups_rows = [[r for r, g in zip(rows, groups) if g == k] for k in range(3)]
        # A group with nobody left keeps its center.
        centers = [tuple(sum(c) / len(mine) for c in zip(*mine)) if mine else centers[k] for k, mine in enumerate(groups_rows)]


def random_start(seed):
    return [rows[i] for i in random.Random(seed).sample(range(48), 3)]


def plus_plus(seed):
    """k-means++: the first center at random, each next one a subscriber picked with a chance that grows with the
    squared distance to the nearest center chosen so far."""
    rng = random.Random(seed)
    centers = [rows[rng.randrange(48)]]
    while len(centers) < 3:
        far = [min(math.dist(r, c) ** 2 for c in centers) for r in rows]
        at, total = rng.random() * sum(far), 0
        for r, d in zip(rows, far):
            total += d
            if total >= at:
                centers.append(r)
                break
    return centers


def draw(centers, groups=None):
    dots = [point(x, y, None if groups is None else GROUPS[g]) for (x, y), g in zip(rows, groups or [None] * 48)]
    return plot(*AXES, points=dots + [point(x, y, GROUPS[k], big=True) for k, (x, y) in enumerate(centers)], groups=GROUPS, equal=True)


def kinds(groups):
    """For each group, how many subscribers of each of the 3 kinds (rows 0-15, 16-31, 32-47) it holds."""
    return [dict(sorted(Counter(i // 16 for i, g in enumerate(groups) if g == k).items())) for k in range(3)]


# 1,000 starts of each: the share that end at the lowest inertia, 8.3, and the others.
ends = {}
for name, start in (("random", random_start), ("k-means++", plus_plus)):
    ends[name] = Counter(round(inertia(c, g), 1) for c, g, _ in (k_means(start(seed)) for seed in range(1000)))
assert ends["random"][8.3] == 784 and ends["k-means++"][8.3] == 968
assert min(min(e) for e in ends.values()) == 8.3  # nothing below 8.3 was found, in 2,000 runs

bad = random_start(18)
centers, groups, moves = k_means(bad)
assert [rows.index(c) for c in bad] == [11, 7, 42] and [i // 16 for i in (11, 7, 42)] == [0, 0, 2]  # two centers in one kind, none in the other
assert round(inertia(centers, groups), 1) == 38.2 and moves == 4 and sorted(len(k) for k in kinds(groups)) == [1, 1, 2]
assert sorted(sum(k.values()) for k in kinds(groups)) == [8, 8, 32]  # one group of 32 holds two kinds of cooks
good = plus_plus(2)
good_centers, good_groups, good_moves = k_means(good)
assert [[i for i, r in enumerate(rows) if r == c][0] // 16 for c in good] == [0, 1, 2] and good_moves == 1
assert round(inertia(good_centers, good_groups), 1) == 8.3 and sorted(sum(k.values()) for k in kinds(good_groups)) == [16, 16, 16]

step("First try: 3 subscribers picked at random. Two are quick-meat cooks, close together, and none is a veggie or family cook.", draw(bad))
step("k-means stops after 4 moves, at inertia 38.2: one group of 32 holds the veggie and family cooks, and the quick-meat cooks are split in two groups of 8.", draw(centers, groups))
step("Second try, k-means++: the first center at random, then each next one drawn with a chance that grows with its squared distance to the nearest chosen. One of each kind.", draw(good))
step(
    "k-means stops after 1 move, at inertia 8.3: one group for each kind of cook, 16 each. Over 1,000 starts: random 784 end at 8.3 and k-means++ 968, the rest in a worse place.",
    draw(good_centers, good_groups),
)
