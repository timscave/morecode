"""A forest grows each tree on its own draw of the subscribers, made with replacement: some are drawn
twice, some not at all. The trees then vote."""

import math
import random

from visuals import column, records, still, step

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
    """n subscribers in n different places, as the 40 are."""
    rng, rows = random.Random(seed), []
    while len(rows) < n:
        row = subscriber(rng)
        if all(row[0] != other[0] for other in rows):
            rows.append(row)
    return rows


def gini(cancels, n):
    return 2 * (cancels / n) * (1 - cancels / n)


def grow(rows, depth):
    """A tree `depth` questions deep: a leaf is (1 or 0,), a question (column, cut, yes, no, text)."""
    cancels = sum(y for _, y in rows)
    if depth == 0 or cancels in (0, len(rows)):
        return (int(2 * cancels > len(rows)),)
    best = None
    for c in (0, 1):
        order = sorted(rows, key=lambda r: r[0][c])
        left = 0
        for k, (spot, y) in enumerate(order[:-1]):
            left += y
            a, b = spot[c], order[k + 1][0][c]
            if a != b:
                score = ((k + 1) * gini(left, k + 1) + (len(rows) - k - 1) * gini(cancels - left, len(rows) - k - 1)) / len(rows)
                if best is None or score < best[0] - 1e-12:
                    best = (score, c, a, (a + b) / 2)
    if best is None:
        return (int(2 * cancels > len(rows)),)
    _, c, a, cut = best
    text = f"weeks ≤ {a}" if c == 0 else f"stars ≤ {a}"
    return (c, cut, grow([r for r in rows if r[0][c] < cut], depth - 1), grow([r for r in rows if r[0][c] >= cut], depth - 1), text)


def vote(tree, spot):
    while len(tree) > 1:
        tree = tree[2] if spot[tree[0]] < tree[1] else tree[3]
    return tree[0]


rng, rows = random.Random(172), []
while len(rows) < 40:
    row = subscriber(rng)
    if all(row[0] != other[0] for other in rows):
        rows.append(row)
eight = rows[24:32]  # subscribers 4001 to 4008
n = len(eight)
assert sum(y for _, y in eight) == 3  # 3 of the 8 cancelled

draw = random.Random(1)
draws = [[draw.randrange(n) for _ in range(n)] for _ in range(3)]
counts = [[d.count(i) for i in range(n)] for d in draws]
trees = [grow([eight[i] for i in d], 2) for d in draws]
different = [sum(1 for c in cs if c) for cs in counts]
assert all(sum(cs) == 8 for cs in counts) and different == [5, 5, 5]
assert round(8 * (7 / 8) ** 8, 2) == 2.75 and round(8 * (1 - (7 / 8) ** 8), 2) == 5.25  # left out, and drawn, on average
assert round((7 / 8) ** 8, 3) == 0.344 and round((39 / 40) ** 40, 3) == 0.363 and round(math.exp(-1), 3) == 0.368

NEW = (1, 1.5)  # a new subscriber: 1 week away, 1.5 stars (not one of the 8)
assert NEW not in [x for x, _ in eight]
votes = [vote(t, NEW) for t in trees]
assert votes == [1, 0, 1] and [t[4] for t in trees] == ["weeks ≤ 2", "weeks ≤ 1", "stars ≤ 1.8"]

COLS = ["id", "cancel", "t1", "t2", "t3"]


def table(shown, now=None):
    """The 8 subscribers and, for each tree drawn so far, how many times it drew them; the ones a
    tree never drew are faded."""
    body = []
    for i, (_, y) in enumerate(eight):
        body.append([4001 + i, "yes" if y else "no"] + [counts[t][i] if t < shown else "·" for t in range(3)])
    left_out = [i for i in range(n) if now is not None and counts[now][i] == 0]
    return records(COLS, body, focus=None if now is None else COLS[2 + now], bad=left_out)


step("8 Potlark subscribers, 3 of whom cancelled. Each tree of a forest gets its own draw of 8.", table(0))
for t in range(3):
    step(
        f"Tree {t + 1} draws 8 times, putting each back: {different[t]} different subscribers, {n - different[t]} left out (faded).",
        table(t + 1, t),
    )
step("Each tree is grown on its own draw, so the three trees differ. The forest's answer is the vote of the three.", table(3))
