"""DBSCAN on 54 subscribers: core points have at least 5 subscribers within eps (themselves included), a
cluster grows from core point to core point, border points join it, and the rest is noise. eps comes from a
rule; a smaller and a larger eps show what the two settings do."""

import math
import random

from visuals import level, plot, point, step

GROUPS = ("group 1", "group 2", "group 3")
AXES = ("veggie share, scaled", -2, 3), ("cooking time, scaled", -2, 3)
LEAST = 5  # points within eps, the point itself included


def subscribers(seed):
    """The 48 subscribers of cluster-kmeans (3 kinds of cooks, 16 each, the third kind spread wider), and 6 odd ones."""
    rng = random.Random(seed)
    kinds = [((0.15, 25), (0.08, 4)), ((0.8, 38), (0.08, 4)), ((0.4, 55), (0.12, 7))]
    found = [(round(min(max(rng.gauss(m[0], s[0]), 0.02), 0.98), 2), round(rng.gauss(m[1], s[1]), 1)) for m, s in kinds for _ in range(16)]
    return found + [(0.5, 28), (0.95, 70), (0.05, 60), (0.65, 85), (0.65, 22), (0.27, 40)]


raw = subscribers(11)
mean = [sum(c) / 54 for c in zip(*raw)]
spread = [math.sqrt(sum((v - m) ** 2 for v in c) / 54) for c, m in zip(zip(*raw), mean)]
rows = [tuple((v - m) / s for v, m, s in zip(r, mean, spread)) for r in raw]


def dbscan(eps):
    """The cluster of each subscriber (None for noise) and which are core points."""
    near = [[j for j, q in enumerate(rows) if math.dist(r, q) <= eps] for r in rows]
    core = [len(n) >= LEAST for n in near]
    label, found = [None] * 54, 0
    for i in range(54):
        if label[i] is None and core[i]:
            label[i], stack = found, [i]
            while stack:
                u = stack.pop()
                for v in near[u]:
                    if label[v] is None:
                        label[v] = found
                        if core[v]:  # only a core point passes the cluster on
                            stack.append(v)
            found += 1
    return label, core, near


# eps from a rule: the distance to the 5th nearest subscriber (themselves included) that 4 in 5 have or less.
fifth = sorted(sorted(math.dist(r, q) for q in rows)[LEAST - 1] for r in rows)
eps = round(fifth[math.ceil(0.8 * 54) - 1], 2)
label, core, near = dbscan(eps)
sizes = lambda lab: sorted((lab.count(c) for c in set(lab) - {None}), reverse=True)
assert eps == 0.57 and sizes(label) == [17, 16, 14] and label.count(None) == 7 and sum(core) == 43
small, small_core, _ = dbscan(0.3)
large, _, _ = dbscan(0.8)
assert sizes(small) == [15, 15, 9] and small.count(None) == 15 and sum(small[i] is None for i in range(32, 48)) == 7  # 7 of the 16 third-kind cooks
assert sizes(large) == [34, 16] and large.count(None) == 4
# Each cluster is made of core points that reach one another, plus border points: within eps of a core point, with fewer than 5 near.
borders = [i for i in range(54) if label[i] is not None and not core[i]]
assert all(any(core[j] and label[j] == label[i] for j in near[i]) for i in borders) and len(borders) == 4
# A core point's neighbors: one of the first cluster's.
asked = max((i for i in range(54) if label[i] == 0 and core[i]), key=lambda i: len(near[i]))


def draw(lab, cores=None, only=None, ring=None, mark_noise=False):
    dots = []
    for i, ((x, y), g) in enumerate(zip(rows, lab)):
        shown = g is not None and (only is None or g == only)
        dots.append(point(x, y, GROUPS[g] if shown else None, mark="now" if cores and cores[i] else ("bad" if mark_noise and g is None else None)))
    lines = [level(lambda a, b: math.dist((a, b), ring), eps, ring)] if ring else []
    return plot(*AXES, points=dots, lines=lines, groups=GROUPS, equal=True)


nothing = [None] * 54
step(f"54 subscribers who cook: 3 kinds of cooks, 16 each, and 6 odd ones. eps = {eps}: the ring around one subscriber holds {len(near[asked])} subscribers, itself included.", draw(nothing, ring=rows[asked]))
step(f"A subscriber with at least 5 within eps, itself included, is a core point (ringed): {sum(core)} of 54. The 11 others are not.", draw(nothing, cores=core))
step("A cluster starts at a core point. Whoever is within eps of a core point joins it, and the core points among them pass it on: here the first group.", draw(label, cores=core, only=0))
step(f"All three clusters: 17, 16 and 14 subscribers. {len(borders)} of them are border points, within eps of a core point but with fewer than 5 near. {label.count(None)} are noise (red ring).", draw(label, mark_noise=True))
step("A smaller eps, 0.3: the clusters shrink to 15, 15 and 9, and 15 are noise, 7 of them from the third kind of cook, who are spread wider.", draw(small, mark_noise=True))
step("A larger eps, 0.8: the quick-meat and family cooks run together into one cluster of 34 (2 odd ones with them), and only 4 are noise.", draw(large, mark_noise=True))
