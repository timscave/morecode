"""Two curved groups: k-means with k = 2 cuts them across, because its lowest inertia is a different split;
DBSCAN, which follows dense points, finds them. Assumed data: two bands of 30 subscribers each."""

import math
import random

from visuals import column, plot, point, still

GROUPS = ("group 1", "group 2")
AXES = ("veggie share, scaled", -2.5, 2.5), ("cooking time, scaled", -2.5, 2.5)


def bands(seed):
    """Two curved bands of 30 subscribers, made up: one arches over the other, as two half circles do."""
    rng = random.Random(seed)
    first = [(math.cos(t), math.sin(t)) for t in (math.pi * i / 29 for i in range(30))]
    second = [(1 - math.cos(t), 0.5 - math.sin(t)) for t in (math.pi * i / 29 for i in range(30))]
    return [(x + rng.gauss(0, 0.05), y + rng.gauss(0, 0.05)) for x, y in first + second]


raw = bands(1)
mean = [sum(c) / 60 for c in zip(*raw)]
spread = [math.sqrt(sum((v - m) ** 2 for v in c) / 60) for c, m in zip(zip(*raw), mean)]
rows = [tuple((v - m) / s for v, m, s in zip(r, mean, spread)) for r in raw]
truth = [0] * 30 + [1] * 30


def k_means(centers):
    groups = None
    while True:
        now = [min(range(2), key=lambda k: (math.dist(r, centers[k]), k)) for r in rows]
        if now == groups:
            return groups
        groups = now
        mine = [[r for r, g in zip(rows, groups) if g == k] for k in range(2)]
        centers = [tuple(sum(c) / len(m) for c in zip(*m)) if m else centers[k] for k, m in enumerate(mine)]


def inertia(groups):
    centers = [tuple(sum(c) / len(mine) for c in zip(*mine)) for mine in ([r for r, g in zip(rows, groups) if g == k] for k in range(2))]
    return sum(math.dist(r, centers[g]) ** 2 for r, g in zip(rows, groups))


def dbscan(eps, least):
    """A point with at least `least` points within eps (itself included) is a core point. A cluster is the core
    points that reach one another within eps, and the points within eps of them. The rest is noise (None)."""
    near = [[j for j, q in enumerate(rows) if math.dist(r, q) <= eps] for r in rows]
    core = [len(n) >= least for n in near]
    label, found = [None] * 60, 0
    for i in range(60):
        if label[i] is None and core[i]:
            label[i], stack = found, [i]
            while stack:
                u = stack.pop()
                for v in near[u]:
                    if label[v] is None:
                        label[v] = found
                        if core[v]:
                            stack.append(v)
            found += 1
    return label


# k-means: the lowest inertia of 20 random starts.
rng = random.Random(1)
runs = [k_means([rows[i] for i in rng.sample(range(60), 2)]) for _ in range(20)]
means = min(runs, key=inertia)
assert inertia(means) < inertia(truth)  # the split k-means gives has the lower inertia: the two bands are not it
mixed = min(sum(a != b for a, b in zip(means, truth)), sum(a == b for a, b in zip(means, truth)))  # subscribers in the wrong band
# eps from a rule: the distance to the 5th nearest point (itself included) that 4 in 5 of the subscribers have or less.
fifth = sorted(sorted(math.dist(r, q) for q in rows)[4] for r in rows)
eps = round(fifth[math.ceil(0.8 * 60) - 1], 2)
found = dbscan(eps, 5)
assert (round(inertia(means), 1), round(inertia(truth), 1), mixed) == (51.1, 68.0, 11)
assert eps == 0.51 and sorted(found.count(c) for c in set(found)) == [1, 29, 30]
assert {found[i] for i in range(30)} <= {0, None} and {found[i] for i in range(30, 60)} <= {1, None}  # DBSCAN's two clusters are the two bands
smaller = dbscan(0.35, 5)
assert sorted(smaller.count(c) for c in set(smaller) - {None}) == [5, 10, 15] and smaller.count(None) == 30  # eps 0.35: 3 small clusters and 30 noise


def draw(labels):
    dots = [point(x, y, None if g is None else GROUPS[g], mark="bad" if g is None else None) for (x, y), g in zip(rows, labels)]
    return plot(*AXES, points=dots, groups=GROUPS, equal=True)


still(
    "Two curved bands of 30 subscribers. k-means, k = 2, cuts across them: 11 are in the wrong band, though its inertia, 51.1, is lower than the bands' 68.0. DBSCAN follows them: 29 and 30, and 1 noise point.",
    column(draw(means), title="k-means, k = 2", note="Inertia 51.1; the two bands as groups: 68.0."),
    column(draw(found), title="DBSCAN, eps 0.51, 5 points", note="1 subscriber is noise (red ring)."),
)
