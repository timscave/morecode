"""A tree reads as a list of rules, one for each leaf, and its questions do not change when the
columns are counted in other units: only the order of a column's values counts."""

import random

from visuals import column, records, still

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




def forty(seed):
    rng, rows = random.Random(seed), []
    while len(rows) < 40:
        row = subscriber(rng)
        if all(row[0] != other[0] for other in rows):  # no two in one place
            rows.append(row)
    return [x for x, _ in rows], [y for _, y in rows]


def pool(seed, n):
    rng, rows = random.Random(seed), []
    while len(rows) < n:
        row = subscriber(rng)
        if all(row[0] != other[0] for other in rows):  # no two in one place
            rows.append(row)
    return rows


def gini(cancels, n):
    return 2 * (cancels / n) * (1 - cancels / n)


def grow(rows, depth, bounds):
    """The leaves of a tree `depth` questions deep, each as (its rules, its subscribers, its cancels),
    and the cut of every question in the order they are asked."""
    cancels = sum(y for _, y in rows)
    if depth == 0 or cancels in (0, len(rows)):
        return [(bounds, len(rows), cancels)], []
    best = None
    for c in (0, 1):
        order = sorted(rows, key=lambda r: r[0][c])
        left_cancels = 0
        for k, (spot, y) in enumerate(order[:-1]):
            left_cancels += y
            a, b = spot[c], order[k + 1][0][c]
            if a != b:
                nl = k + 1
                score = (nl * gini(left_cancels, nl) + (len(rows) - nl) * gini(cancels - left_cancels, len(rows) - nl)) / len(rows)
                if best is None or score < best[0] - 1e-12:
                    best = (score, c, a, (a + b) / 2)
    _, c, a, cut = best
    low, high = dict(bounds), dict(bounds)
    low[c] = (bounds[c][0], min(a, bounds[c][1]))  # at most a
    high[c] = (max(a, bounds[c][0]), bounds[c][1])  # more than a
    yes, yes_cuts = grow([r for r in rows if r[0][c] < cut], depth - 1, low)
    no, no_cuts = grow([r for r in rows if r[0][c] >= cut], depth - 1, high)
    return yes + no, [(c, a)] + yes_cuts + no_cuts


FAR = 10**6  # no upper bound


def rule(bounds):
    parts = []
    for c, name in ((0, "weeks"), (1, "stars")):
        low, high = bounds[c]
        if low > -1 and high < FAR:
            parts.append(f"{low}<{name}≤{high}")
        elif high < FAR:
            parts.append(f"{name}≤{high}")
        elif low > -1:
            parts.append(f"{name}>{low}")
    return ", ".join(parts)


NONE = {0: (-1, FAR), 1: (-1, FAR)}
rows = pool(172, 40)
assert sum(y for _, y in rows) == 15  # a sample picked for the lesson: 15 of 40 cancelled, not 1 in 10
leaves, cuts = grow(rows, 3, NONE)
table = [(rule(b), f"{c} of {n}") for b, n, c in leaves]
assert table == [
    ("weeks≤2, stars≤1.5", "1 of 4"),
    ("weeks≤2, 1.5<stars≤2.1", "5 of 9"),
    ("weeks≤2, stars>2.1", "0 of 18"),
    ("weeks>2", "9 of 9"),
]
assert sum(n for _, n, _ in leaves) == 40


def says(leaves, spot):
    """The answer of the leaf whose rules the subscriber meets: cancels (1) if more than half did."""
    for bounds, n, cancels in leaves:
        if all(bounds[c][0] < spot[c] <= bounds[c][1] for c in (0, 1)):
            return int(2 * cancels > n)


# The same 40, with weeks counted in days and stars in hundredths of a star: another scale, no change.
scaled = [((7 * w, round(100 * s)), y) for (w, s), y in rows]
days, scaled_cuts = grow(scaled, 3, NONE)
assert scaled_cuts == [(0, 14), (1, 210), (1, 150)] and cuts == [(0, 2), (1, 2.1), (1, 1.5)]
assert all(says(leaves, x) == says(days, (7 * x[0], round(100 * x[1]))) for x, _ in rows)
fresh = [subscriber(random.Random(4242 + i))[0] for i in range(2000)]
assert all(says(leaves, x) == says(days, (7 * x[0], round(100 * x[1]))) for x in fresh)
assert says(leaves, (1, 2.0)) == 1  # the new subscriber of the opening picture: cancels

units = [(f"weeks ≤ {a}" if c == 0 else f"stars ≤ {a}", f"days ≤ {b}" if c == 0 else f"hundredths ≤ {b}") for (c, a), (_, b) in zip(cuts, scaled_cuts)]
still(
    "A tree is a list of rules, one for each leaf. Counting weeks in days and stars in hundredths asks the same questions.",
    column(records(["rule", "cancelled"], table, focus="cancelled"), title="the rules of the tree of 40"),
    column(records(["question", "new units"], units), title="same tree, other units"),
)
