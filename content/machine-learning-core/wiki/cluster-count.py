"""How many clusters: the inertia of the best of 20 k-means++ starts for each k, and the mean silhouette. Both
are hints: the same curves are drawn for 48 subscribers with 3 kinds of cooks and for 48 with no groups."""

import math
import random

from visuals import column, line, plot, still

AXES = ("clusters k", 1, 8), ("score", 0, 1)
KS = range(1, 9)


def kinds_of_cooks(seed):
    """The 48 subscribers of cluster-kmeans: 3 kinds of cooks, 16 each."""
    rng = random.Random(seed)
    kinds = [((0.15, 25), (0.08, 4)), ((0.8, 38), (0.08, 4)), ((0.4, 55), (0.12, 7))]
    return [
        (round(min(max(rng.gauss(m[0], s[0]), 0.02), 0.98), 2), round(rng.gauss(m[1], s[1]), 1)) for m, s in kinds for _ in range(16)
    ]


def spread_evenly(seed):
    """48 subscribers with no groups: both columns drawn evenly over the same ranges."""
    rng = random.Random(seed)
    return [(round(rng.uniform(0.02, 0.98), 2), round(rng.uniform(20, 80), 1)) for _ in range(48)]


def scaled(raw):
    mean = [sum(c) / len(raw) for c in zip(*raw)]
    spread = [math.sqrt(sum((v - m) ** 2 for v in c) / len(raw)) for c, m in zip(zip(*raw), mean)]
    return [tuple((v - m) / s for v, m, s in zip(r, mean, spread)) for r in raw]


def k_means(rows, centers):
    groups = None
    while True:
        now = [min(range(len(centers)), key=lambda k: (math.dist(r, centers[k]), k)) for r in rows]
        if now == groups:
            return groups, sum(math.dist(r, centers[g]) ** 2 for r, g in zip(rows, groups))
        groups = now
        mine = [[r for r, g in zip(rows, groups) if g == k] for k in range(len(centers))]
        centers = [tuple(sum(c) / len(m) for c in zip(*m)) if m else centers[k] for k, m in enumerate(mine)]


def plus_plus(rows, k, rng):
    centers = [rows[rng.randrange(len(rows))]]
    while len(centers) < k:
        far = [min(math.dist(r, c) ** 2 for c in centers) for r in rows]
        at, total = rng.random() * sum(far), 0
        for r, d in zip(rows, far):
            total += d
            if total >= at:
                centers.append(r)
                break
    return centers


def best_of_20(rows, k):
    """The groups and the inertia of the lowest of 20 runs of k-means from k-means++ starts."""
    rng = random.Random(k)
    return min((k_means(rows, plus_plus(rows, k, rng)) for _ in range(20)), key=lambda run: run[1])


def silhouette(rows, groups):
    """For each subscriber: a is the mean distance to the others of its group, b the lowest mean distance to
    another group, and (b − a) ÷ the larger of the two. The mean of these over all subscribers."""
    total = 0
    for i, r in enumerate(rows):
        own = [math.dist(r, q) for j, q in enumerate(rows) if groups[j] == groups[i] and j != i]
        if not own:
            continue  # a group of one scores 0
        a = sum(own) / len(own)
        b = min(
            sum(math.dist(r, q) for j, q in enumerate(rows) if groups[j] == c) / sum(1 for g in groups if g == c)
            for c in set(groups)
            if c != groups[i]
        )
        total += (b - a) / max(a, b)
    return total / len(rows)


def curves(rows):
    runs = {k: best_of_20(rows, k) for k in KS}
    inertia = [runs[k][1] / runs[1][1] for k in KS]  # as a share of the inertia of k = 1
    return inertia, [silhouette(rows, runs[k][0]) for k in KS if k > 1]


with_groups, with_none = curves(scaled(kinds_of_cooks(11))), curves(scaled(spread_evenly(9)))
assert [round(v, 2) for v in with_groups[0]] == [1, 0.41, 0.09, 0.06, 0.05, 0.04, 0.04, 0.03]
assert [round(v, 2) for v in with_groups[1]] == [0.59, 0.75, 0.65, 0.54, 0.52, 0.4, 0.42]
assert [round(v, 2) for v in with_none[0]] == [1, 0.56, 0.29, 0.22, 0.16, 0.12, 0.09, 0.07]
assert [round(v, 2) for v in with_none[1]] == [0.39, 0.45, 0.42, 0.43, 0.42, 0.45, 0.46]
assert max(with_groups[1]) == with_groups[1][1] and round(max(with_none[1]), 2) == 0.46 and round(min(with_none[1]), 2) == 0.39  # highest at k = 3 for the cooks


def panel(curve, title, note):
    inertia, silhouettes = curve
    return column(
        plot(*AXES, lines=[line(list(zip(KS, inertia)), name="inertia"), line(list(zip(range(2, 9), silhouettes)), name="silhouette", mark="now")]),
        title=title,
        note=note,
    )


still(
    "Inertia (as a share of its value at k = 1) falls less and less after k = 3 for the cooks, and the silhouette is highest, 0.75, at 3. For 48 subscribers with no groups the silhouette still reaches 0.46.",
    panel(with_groups, "3 kinds of cooks", "Silhouette: 0.59, 0.75, 0.65, 0.54 for k = 2 to 5."),
    panel(with_none, "No groups at all", "Inertia falls smoothly; silhouette stays between 0.39 and 0.46."),
)
