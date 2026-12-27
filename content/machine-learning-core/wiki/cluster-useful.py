"""Is a clustering useful? k-means on 600 subscribers, no labels: is it the same on 600 others, can the groups
be named from their columns, and do they differ in what Potlark acts on, whether they cancel? The cancels
are counted on the 600 others, which did not form the groups."""

import itertools
import math
import random

from visuals import column, records, still

KINDS = [("quick", (0.15, 25), (0.08, 4), 0.40, 0.05), ("veggie", (0.8, 38), (0.08, 4), 0.35, 0.08), ("family", (0.4, 55), (0.12, 7), 0.25, 0.19)]


def subscribers(seed, n=600):
    """n made-up subscribers: (veggie share, minutes), in 3 kinds of cooks with 40%, 35% and 25% of them, and whether they
    cancelled: the chance is assumed to be 5%, 8% and 19% by kind, about 1 in 10 over all."""
    rng = random.Random(seed)
    rows, cancels = [], []
    for _ in range(n):
        kind = rng.choices(KINDS, [k[3] for k in KINDS])[0]
        rows.append((round(min(max(rng.gauss(kind[1][0], kind[2][0]), 0.02), 0.98), 2), round(rng.gauss(kind[1][1], kind[2][1]), 1)))
        cancels.append(rng.random() < kind[4])
    return rows, cancels


def scaler(rows):
    mean = [sum(c) / len(rows) for c in zip(*rows)]
    spread = [math.sqrt(sum((v - m) ** 2 for v in c) / len(rows)) for c, m in zip(zip(*rows), mean)]
    return lambda xs: [tuple((v - m) / s for v, m, s in zip(x, mean, spread)) for x in xs]


def nearest(row, centers):
    return min(range(len(centers)), key=lambda k: (math.dist(row, centers[k]), k))


def k_means(rows, centers):
    groups = None
    while True:
        now = [nearest(r, centers) for r in rows]
        if now == groups:
            return centers, groups
        groups = now
        mine = [[r for r, g in zip(rows, groups) if g == k] for k in range(len(centers))]
        centers = [tuple(sum(c) / len(m) for c in zip(*m)) if m else centers[k] for k, m in enumerate(mine)]


def best_of_20(rows, k=3):
    """The centers of the lowest inertia of 20 runs from k-means++ starts."""
    rng = random.Random(7)
    runs = []
    for _ in range(20):
        centers = [rows[rng.randrange(len(rows))]]
        while len(centers) < k:
            far = [min(math.dist(r, c) ** 2 for c in centers) for r in rows]
            at, total = rng.random() * sum(far), 0
            for r, d in zip(rows, far):
                total += d
                if total >= at:
                    centers.append(r)
                    break
        runs.append(k_means(rows, centers))
    return min(runs, key=lambda run: sum(math.dist(r, run[0][g]) ** 2 for r, g in zip(rows, run[1])))


def silhouette(rows, groups):
    total = 0
    for i, r in enumerate(rows):
        means = {}
        for g in set(groups):
            others = [math.dist(r, q) for j, q in enumerate(rows) if groups[j] == g and j != i]
            means[g] = sum(others) / len(others)
        a = means.pop(groups[i])
        b = min(means.values())
        total += (b - a) / max(a, b)
    return total / len(rows)


first, _ = subscribers(1)  # the 600 that form the groups: their cancels are not used
second, cancels = subscribers(2)  # 600 others
scale = scaler(first)
centers, groups = best_of_20(scale(first))
# Name each group by its columns.
means = [[sum(c) / len(m) for c in zip(*m)] for m in ([r for r, g in zip(first, groups) if g == k] for k in range(3))]
order = sorted(range(3), key=lambda k: means[k][1])  # by minutes: quick, veggie, family
assert [round(means[k][0], 2) for k in order] == [0.15, 0.78, 0.4] and [round(means[k][1]) for k in order] == [25, 38, 54]
sizes = [groups.count(k) for k in order]
assert sizes == [254, 196, 150]
assert round(silhouette(scale(first), groups), 2) == 0.7
# The same on 600 others: the groups they make alone, and the group the first centers give them.
own_centers, own = best_of_20(scaler(second)(second))
by_first = [nearest(r, centers) for r in scale(second)]
agree = max(sum(a == p[b] for a, b in zip(by_first, own)) for p in itertools.permutations(range(3)))
assert agree == 599
# What differs: the cancels among the 600 others, in the groups the first centers give them.
cancelled = [sum(c for c, g in zip(cancels, by_first) if g == k) for k in order]
size = [by_first.count(k) for k in order]
assert (size, cancelled, sum(cancels)) == ([228, 226, 146], [8, 24, 20], 52)
percent = [f"{100 * c / n:.1f}%" for c, n in zip(cancelled, size)]


def fisher(a, n1, b, n2):
    """The two-sided exact chance of a split of a + b cancels between groups of n1 and n2 as uneven as this one, or more."""
    pr = lambda x: math.comb(n1, x) * math.comb(n2, a + b - x) / math.comb(n1 + n2, a + b)
    return sum(pr(x) for x in range(max(0, a + b - n2), min(n1, a + b) + 1) if pr(x) <= pr(a) * (1 + 1e-9))


# This draw cannot tell the veggie cooks from the family cooks (24 of 226 against 20 of 146), but the assumed chances, 8% and
# 19%, differ: over 100 other draws of 600, the exact test separates them (below 0.05) in 82.
assert round(fisher(cancelled[1], size[1], cancelled[2], size[2]), 2) == 0.41
separate = 0
for seed in range(100, 200):
    more, more_cancels = subscribers(seed)
    given = [nearest(r, centers) for r in scale(more)]
    n = [given.count(k) for k in order]
    c = [sum(x for x, g in zip(more_cancels, given) if g == k) for k in order]
    separate += fisher(c[1], n[1], c[2], n[2]) < 0.05
assert separate == 82
assert percent == ["3.5%", "10.6%", "13.7%"]

still(
    f"Groups made on 600 subscribers, named from their columns. On 600 others the cancels differ: {', '.join(percent)}.",
    column(
        records(["group", "veggie", "minutes"], [["quick", "15%", "25"], ["veggie", "78%", "38"], ["family", "40%", "54"]]),
        title="What each group cooks",
        note="Mean over the 600 that made the groups; silhouette 0.70.",
    ),
    column(
        records(["group", "size", "cancels"], [[n, str(s), f"{c}, {p}"] for n, s, c, p in zip(["quick", "veggie", "family"], size, cancelled, percent)]),
        title="600 others",
        note="52 cancelled, 8.7%: not Potlark's 1 in 10. Chances by kind are assumed.",
    ),
)
