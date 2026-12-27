"""The questions of a tree are cuts of the plane: each leaf is a box, shaded with the answer most of its
subscribers had. The deeper the tree, the more boxes, and the fewer training subscribers in a wrong one."""

import random

from visuals import box, line, plot, point, step

WEEKS, SHARE = range(9), [30, 20, 14, 10, 8, 6, 5, 4, 3]  # an assumed spread of weeks since the last box
GROUPS = ("cancelled", "stayed")
AXES = ("weeks since last box", 0, 8), ("average stars", 1, 5)


def subscriber(rng):
    """One made-up subscriber: (weeks since the last box, average stars) and 1 if they cancelled.
    The rule is assumed: a long time away, or low stars a few weeks away, make a cancel likely."""
    away, stars = rng.choices(WEEKS, SHARE)[0], round(rng.uniform(1, 5), 1)
    late, weeks = min(rng.randint(0, 3), rng.randint(0, 3)), rng.randint(1, 150)
    rng.choice([3, 5])
    if away >= 5:
        p = 0.85 if stars < 3.5 else 0.45
    elif away >= 3:
        p = 0.7 if stars < 3 else 0.1
    else:
        p = 0.45 if stars < 2 else 0.04
    p += 0.15 * (late >= 2) + 0.1 * (6 < weeks <= 12)
    return (away, stars), int(rng.random() < p)


rng, rows = random.Random(172), []
while len(rows) < 40:
    row = subscriber(rng)
    if all(row[0] != other[0] for other in rows):  # no two in one place
        rows.append(row)
X, Y = [x for x, _ in rows], [y for _, y in rows]
assert sum(Y) == 15  # a sample picked for the lesson: 15 of 40 cancelled, not 1 in 10


def gini(cancels, n):
    return 2 * (cancels / n) * (1 - cancels / n)


def best_split(idx):
    """The cut of one column with the lowest mean Gini over its two sides: (score, column, cut)."""
    best = None
    for column in (0, 1):
        order = sorted(idx, key=lambda i: X[i][column])
        left_cancels = 0
        for k, i in enumerate(order[:-1]):
            left_cancels += Y[i]
            a, b = X[i][column], X[order[k + 1]][column]
            if a != b:
                n, nl = len(idx), k + 1
                score = (nl * gini(left_cancels, nl) + (n - nl) * gini(sum(Y[j] for j in idx) - left_cancels, n - nl)) / n
                if best is None or score < best[0] - 1e-12:
                    best = (score, column, (a + b) / 2)
    return best


def grow(idx, depth, edges):
    """The leaves of a tree `depth` questions deep: (box, the subscribers in it). A cut is drawn as
    a line across the box it splits."""
    cancels = sum(Y[i] for i in idx)
    if depth == 0 or cancels in (0, len(idx)):
        return [(edges, idx)], []
    _, column, cut = best_split(idx)
    below, above = dict(edges), dict(edges)
    below[("right", "top")[column]] = cut
    above[("left", "bottom")[column]] = cut
    ends = [edges[("bottom", "left")[column]], edges[("top", "right")[column]]]
    here = [(cut, e) if column == 0 else (e, cut) for e in ends]
    left, left_cuts = grow([i for i in idx if X[i][column] < cut], depth - 1, below)
    right, right_cuts = grow([i for i in idx if X[i][column] >= cut], depth - 1, above)
    return left + right, [here] + left_cuts + right_cuts


def picture(depth):
    leaves, cuts = grow(list(range(40)), depth, {"left": 0, "right": 8, "bottom": 1, "top": 5})
    areas, wrong = [], set()
    for edges, idx in leaves:
        cancels = sum(Y[i] for i in idx)
        answer = 1 if 2 * cancels > len(idx) else 0
        wrong |= {i for i in idx if Y[i] != answer}
        areas.append(box(**edges, group=GROUPS[0] if answer else GROUPS[1]))
    spots = [point(x, y, GROUPS[c ^ 1], mark="bad" if i in wrong else None) for i, ((x, y), c) in enumerate(zip(X, Y))]
    return plot(*AXES, groups=GROUPS, points=spots, lines=[line(c) for c in cuts], areas=areas), len(leaves), len(wrong)


results = [picture(d) for d in range(4)]
assert [(leaves, wrong) for _, leaves, wrong in results] == [(1, 15), (2, 6), (3, 6), (4, 5)]
sizes = [sorted(len(idx) for _, idx in grow(list(range(40)), d, {"left": 0, "right": 8, "bottom": 1, "top": 5})[0]) for d in range(4)]
assert sizes[1:] == [[9, 31], [9, 13, 18], [4, 9, 9, 18]]
caption = [
    "No question yet: one box, and the answer most gave, stays. The 15 who cancelled are ringed: **15** wrong.",
    "One question, `weeks ≤ 2`: two boxes. The 9 on the right all cancelled. 6 cancels are in the other box: **6** wrong.",
    "A second question, `stars ≤ 2.1`, splits that box. Both parts still answer stays: **6** wrong, purer boxes.",
    "A third question, `stars ≤ 1.5`, splits the box of 13: its upper 9 (5 cancelled) now answer cancels. **5** wrong in four boxes.",
]
for (shown, _, _), say in zip(results, caption):
    step(say, shown)
