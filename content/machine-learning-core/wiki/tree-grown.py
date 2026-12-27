"""A tree grown to the end has no wrong answer on its own 40 training subscribers, and it has fitted their
chance. On new subscribers it is wrong more often than a shallow tree, as many samples show."""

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




def forty(seed):
    rng, rows = random.Random(seed), []
    while len(rows) < 40:
        row = subscriber(rng)
        if all(row[0] != other[0] for other in rows):  # no two in one place
            rows.append(row)
    return [x for x, _ in rows], [y for _, y in rows]


def gini(cancels, n):
    return 2 * (cancels / n) * (1 - cancels / n)


def grow(X, Y, idx, depth, edges):
    """A tree `depth` questions deep, as its leaves (the box, the subscribers in it) and its cuts, each
    drawn as a line across the box it splits."""
    cancels = sum(Y[i] for i in idx)
    if depth == 0 or cancels in (0, len(idx)):
        return [(edges, idx)], []
    best = None
    for column in (0, 1):
        order = sorted(idx, key=lambda i: X[i][column])
        left_cancels = 0
        for k, i in enumerate(order[:-1]):
            left_cancels += Y[i]
            a, b = X[i][column], X[order[k + 1]][column]
            if a != b:
                n, nl = len(idx), k + 1
                score = (nl * gini(left_cancels, nl) + (n - nl) * gini(cancels - left_cancels, n - nl)) / n
                if best is None or score < best[0] - 1e-12:
                    best = (score, column, (a + b) / 2)
    _, column, cut = best
    below, above = dict(edges), dict(edges)
    below[("right", "top")[column]] = cut
    above[("left", "bottom")[column]] = cut
    ends = [edges[("bottom", "left")[column]], edges[("top", "right")[column]]]
    here = [(cut, e) if column == 0 else (e, cut) for e in ends]
    left, left_cuts = grow(X, Y, [i for i in idx if X[i][column] < cut], depth - 1, below)
    right, right_cuts = grow(X, Y, [i for i in idx if X[i][column] >= cut], depth - 1, above)
    return left + right, [here] + left_cuts + right_cuts


WHOLE = {"left": 0, "right": 8, "bottom": 1, "top": 5}
X, Y = forty(172)
assert sum(Y) == 15  # a sample picked for the lesson: 15 of 40 cancelled, not 1 in 10


def answer(Y, leaves, spot):
    """What the tree says for a subscriber: cancels (1) if more than half of the training subscribers
    in their box did; a tie is stays."""
    for edges, idx in leaves:
        if edges["left"] <= spot[0] <= edges["right"] and edges["bottom"] <= spot[1] <= edges["top"]:
            return int(2 * sum(Y[i] for i in idx) > len(idx))
    raise ValueError(spot)


def picture(depth):
    leaves, cuts = grow(X, Y, list(range(40)), depth, WHOLE)
    wrong = {i for i in range(40) if answer(Y, leaves, X[i]) != Y[i]}
    # A plot shades at most 6 boxes: the full tree's 10 are told by their cuts.
    areas = [box(**edges, group=GROUPS[0] if 2 * sum(Y[i] for i in idx) > len(idx) else GROUPS[1]) for edges, idx in leaves][: 6 if depth == 3 else 0]
    spots = [point(x, y, GROUPS[c ^ 1], mark="bad" if i in wrong else None) for i, ((x, y), c) in enumerate(zip(X, Y))]
    return plot(*AXES, groups=GROUPS, points=spots, lines=[line(c) for c in cuts], areas=areas), leaves, wrong


shallow, shallow_leaves, shallow_wrong = picture(3)
full, full_leaves, full_wrong = picture(99)
assert (len(shallow_leaves), len(shallow_wrong)) == (4, 5) and (len(full_leaves), len(full_wrong)) == (10, 0)
alone = sum(len(idx) == 1 for _, idx in full_leaves)
assert alone == 3  # leaves with one subscriber

# New subscribers, drawn the same way: 2,000 of them, of whom 33.9% cancel. Nothing was chosen on them.
rng = random.Random(4242)
fresh = [subscriber(rng) for _ in range(2000)]
assert sum(y for _, y in fresh) == 677  # 33.9% cancel


def share_wrong(X, Y, depth):
    """The share of the 2,000 new subscribers that a tree grown on X and Y to this depth gets wrong."""
    leaves = grow(X, Y, list(range(40)), depth, WHOLE)[0]
    return sum(answer(Y, leaves, spot) != y for spot, y in fresh) / 2000


mine = (share_wrong(X, Y, 3), share_wrong(X, Y, 99))
assert [round(m * 2000) for m in mine] == [546, 533], mine

# One sample says little. 301 other samples of 40, each grown to depth 3 and to the end:
many = [(share_wrong(*forty(2000 + s), 3), share_wrong(*forty(2000 + s), 99)) for s in range(301)]
ordered = [sorted(m[k] for m in many) for k in (0, 1)]
medians = [o[150] for o in ordered]  # the middle of 301
worse = sum(b > a for a, b in many)  # samples where the full tree is the worse
assert [round(m * 2000) for m in medians] == [500, 562] and worse == 233, ([m * 2000 for m in medians], worse)

step("Depth 3: four leaves, **5** of the 40 training subscribers wrong. These are ringed.", shallow)
step("Grown to the end: 10 leaves, **0** wrong on the 40. 3 leaves hold one subscriber each.", full)
step("On 2,000 other subscribers (677 cancel, 1 in 3, not Potlark's 1 in 10): this tree is wrong on **533**, depth 3 on 546. A lucky sample for the full tree: see the next step. Always stays: 677.", full)
step("301 other samples of 40, on the same 2,000: the full tree is wrong on a median **562**, depth 3 on 500. The full tree is the worse in 233 of 301.", full)
