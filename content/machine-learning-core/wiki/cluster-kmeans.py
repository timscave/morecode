"""k-means on 48 subscribers who cook: assign each to its nearest center, move each center to the mean of its
group, and repeat until nothing changes. The inertia, the sum of squared distances to the centers, is
written at every step."""

import math
import random

from visuals import plot, point, step

GROUPS = ("group 1", "group 2", "group 3")
AXES = ("veggie share, scaled", -2, 2.5), ("cooking time, scaled", -2, 2.5)


def subscribers(seed):
    """48 made-up subscribers in 3 kinds of cooks, 16 each: (veggie share of the last 12 boxes' recipes, minutes
    of cooking a recipe takes on average). The kinds are quick meat dinners, veggie dinners, family classics."""
    rng = random.Random(seed)
    kinds = [((0.15, 25), (0.08, 4)), ((0.8, 38), (0.08, 4)), ((0.4, 55), (0.12, 7))]
    return [
        (round(min(max(rng.gauss(m[0], s[0]), 0.02), 0.98), 2), round(rng.gauss(m[1], s[1]), 1)) for m, s in kinds for _ in range(16)
    ]


raw = subscribers(11)
# Each column minus its mean over the 48, over its spread: a distance counts both columns alike.
mean = [sum(c) / 48 for c in zip(*raw)]
spread = [math.sqrt(sum((v - m) ** 2 for v in c) / 48) for c, m in zip(zip(*raw), mean)]
rows = [tuple((v - m) / s for v, m, s in zip(r, mean, spread)) for r in raw]


def nearest(row, centers):
    return min(range(len(centers)), key=lambda k: (math.dist(row, centers[k]), k))


def inertia(centers, groups):
    return sum(math.dist(r, centers[g]) ** 2 for r, g in zip(rows, groups))


def middles(groups):
    return [tuple(sum(c) / len(mine) for c in zip(*mine)) for mine in ([r for r, g in zip(rows, groups) if g == k] for k in range(3))]


def draw(centers, groups=None):
    dots = [point(x, y, None if groups is None else GROUPS[g]) for (x, y), g in zip(rows, groups or [None] * 48)]
    big = [point(x, y, GROUPS[k], big=True) for k, (x, y) in enumerate(centers)]
    return plot(*AXES, points=dots + big, groups=GROUPS, equal=True)


rng = random.Random(25)
start = rng.sample(range(48), 3)  # 3 subscribers picked at random as the first centers
centers = [rows[i] for i in start]
assert start == [24, 0, 13] and [i // 16 for i in start] == [1, 0, 0]  # two of the 3 are the same kind of cook
step("48 subscribers who cook, each column scaled. Three of them picked at random are the first centers: the large shapes. k = 3 is our choice.", draw(centers))
groups, seen, rounds = None, [], 0
while True:
    now = [nearest(r, centers) for r in rows]
    seen.append(round(inertia(centers, now), 1))
    if now == groups:
        step(f"Assign: no subscriber changed group, so the centers stay. It stops after {rounds} moves, at inertia {seen[-1]}.", draw(centers, now))
        break
    groups = now
    step(f"Assign: each subscriber takes the shape of the nearest center. Inertia {seen[-1]}.", draw(centers, groups))
    centers = middles(groups)
    rounds += 1
    seen.append(round(inertia(centers, groups), 1))
    step(f"Move: each center goes to the mean of its group. Inertia {seen[-1]}.", draw(centers, groups))
assert rounds == 4 and len(seen) == 9
assert all(a >= b for a, b in zip(seen, seen[1:]))  # neither step ever raises the inertia
assert seen[-1] == 8.3 and seen[0] > 40 and sorted(len([g for g in groups if g == k]) for k in range(3)) == [16, 16, 16]
