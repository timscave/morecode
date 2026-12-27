"""How a tree chooses its first question: it tries every cut of every column, and keeps the one that
leaves the two sides least mixed, measured by the Gini."""

import math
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


def entropy(cancels, n):
    p = cancels / n
    return -sum(q * math.log2(q) for q in (p, 1 - p) if q)


def cuts(X, Y, measure):
    """Every cut of both columns, with the mean of `measure` over its two sides, each counted by its
    size: (score, column, the largest value on the left, the cut halfway to the next value, the
    size and the cancels of each side)."""
    n, found = len(X), []
    for column in (0, 1):
        order = sorted(range(n), key=lambda i: X[i][column])
        left_cancels = 0
        for k, i in enumerate(order[:-1]):
            left_cancels += Y[i]
            a, b = X[i][column], X[order[k + 1]][column]
            if a != b:
                nl, right_cancels = k + 1, sum(Y) - left_cancels
                score = (nl * measure(left_cancels, nl) + (n - nl) * measure(right_cancels, n - nl)) / n
                found.append((score, column, a, (a + b) / 2, (nl, left_cancels), (n - nl, right_cancels)))
    return found


X, Y = forty(172)
assert (len(X), sum(Y)) == (40, 15)  # a sample picked for the lesson: 15 of 40 cancelled, not 1 in 10
whole = gini(sum(Y), len(Y))
assert round(whole, 3) == 0.469 and round(entropy(sum(Y), len(Y)), 3) == 0.954

tried = cuts(X, Y, gini)
best = min(tried, key=lambda c: c[0])
assert len(tried) == 32 and sum(1 for c in tried if c[1] == 0) == 7  # 7 cuts of weeks, 25 of stars
assert best[1:3] == (0, 2) and round(best[0], 3) == 0.242 and best[4:] == ((31, 6), (9, 9))
assert min(cuts(X, Y, entropy), key=lambda c: c[0])[1:4] == best[1:4]  # entropy picks the same cut here
same = sum(
    min(cuts(*forty(s), gini))[1:4] == min(cuts(*forty(s), entropy))[1:4] for s in range(1000, 2000)
)
assert same == 865, same  # on 1,000 other samples of 40, both measures cut first at the same place this often


def name(column, a):
    return f"weeks ≤ {a}" if column == 0 else f"stars ≤ {a}"


def majority(side):
    return GROUPS[0] if 2 * side[1] > side[0] else GROUPS[1]


def picture(cut=None, mark=None):
    spots = [point(x, y, GROUPS[0] if c else GROUPS[1]) for (x, y), c in zip(X, Y)]
    if cut is None:
        return plot(*AXES, groups=GROUPS, points=spots)
    _, column, a, at, left, right = cut
    if column == 0:
        edge, sides = [(at, 1), (at, 5)], (box(right=at, group=majority(left)), box(left=at, group=majority(right)))
    else:
        edge, sides = [(0, at), (8, at)], (box(top=at, group=majority(left)), box(bottom=at, group=majority(right)))
    return plot(*AXES, groups=GROUPS, points=spots, lines=[line(edge, name=name(column, a), mark=mark)], areas=list(sides))


def say(cut, lead):
    _, column, a, _, left, right = cut
    return (
        f"{lead} `{name(column, a)}`: yes {left[0]} subscribers ({left[1]} cancelled), "
        f"no {right[0]} ({right[1]} cancelled). Mean Gini **{cut[0]:.3f}**."
    )


def pick(column, a):
    return next(c for c in tried if c[1] == column and c[2] == a)


assert min(c[0] for c in tried if c[1] == 1) == pick(1, 2.3)[0] and round(pick(1, 2.3)[0], 3) == 0.427
assert round(pick(0, 1)[0], 3) == 0.402 and pick(0, 1)[4:] == ((23, 5), (17, 10))


step(f"40 subscribers, 15 cancelled and 25 stayed. A mixed set has a high Gini: 2 × 15/40 × 25/40 = **{whole:.3f}**.", picture())
for column, a in ((0, 1), (1, 2.3)):
    cut = pick(column, a)
    step(say(cut, "Try"), picture(cut))
step(say(best, "Try"), picture(best))
step(f"The tree tried all {len(tried)} cuts, 7 of weeks and 25 of stars. `weeks ≤ 2` has the lowest mean Gini, **{best[0]:.3f}**: the first question.", picture(best, "now"))
