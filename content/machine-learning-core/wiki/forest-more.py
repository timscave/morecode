"""More trees in a forest: the variance of its answer falls and then reaches a floor, and the share
wrong on new subscribers falls and flattens. More trees do not make a forest overfit more."""

import random
import statistics

from visuals import column, line, plot, point, still

WEEKS, SHARE = range(9), [30, 20, 14, 10, 8, 6, 5, 4, 3]  # an assumed spread of weeks since the last box
NAMES = ["weeks away", "stars", "late boxes", "subscribed", "recipes"]


def subscriber(rng):
    """One made-up subscriber: weeks away, average stars, late boxes, weeks subscribed, recipes in a
    box, and 1 if they cancelled. The rule is assumed, and the recipes change nothing in it."""
    away, stars = rng.choices(WEEKS, SHARE)[0], round(rng.uniform(1, 5), 1)
    late, weeks, recipes = min(rng.randint(0, 3), rng.randint(0, 3)), rng.randint(1, 150), rng.choice([3, 5])
    if away >= 5:
        p = 0.85 if stars < 3.5 else 0.45
    elif away >= 3:
        p = 0.7 if stars < 3 else 0.1
    else:
        p = 0.45 if stars < 2 else 0.04
    p += 0.15 * (late >= 2) + 0.1 * (6 < weeks <= 12)
    return (away, stars, late, weeks, recipes), int(rng.random() < p)


def draw(seed, n):
    rng = random.Random(seed)
    rows = [subscriber(rng) for _ in range(n)]
    return [x for x, _ in rows], [y for _, y in rows]


def gini(cancels, n):
    return 2 * (cancels / n) * (1 - cancels / n)


def best_cut(X, Y, idx, columns):
    """The cut of one of `columns` with the lowest mean Gini over its two sides: (score, column, cut)."""
    cancels, best = sum(Y[i] for i in idx), None
    for c in columns:
        order = sorted(idx, key=lambda i: X[i][c])
        left = 0
        for k, i in enumerate(order[:-1]):
            left += Y[i]
            a, b = X[i][c], X[order[k + 1]][c]
            if a != b:
                nl = k + 1
                score = (nl * gini(left, nl) + (len(idx) - nl) * gini(cancels - left, len(idx) - nl)) / len(idx)
                if best is None or score < best[0] - 1e-12:
                    best = (score, c, (a + b) / 2)
    return best


def grow(X, Y, idx, depth=99, pick=None, columns=range(5)):
    """A tree: a leaf is (cancels, size), a question (column, cut, yes, no). `pick()` gives the columns
    to try at each question, as a forest does; every row of `idx` counts, a row drawn twice twice."""
    cancels = sum(Y[i] for i in idx)
    if depth == 0 or cancels in (0, len(idx)):
        return (cancels, len(idx))
    best = best_cut(X, Y, idx, pick() if pick else columns)
    if best is None:
        return (cancels, len(idx))
    _, c, cut = best
    return (c, cut, grow(X, Y, [i for i in idx if X[i][c] < cut], depth - 1, pick, columns), grow(X, Y, [i for i in idx if X[i][c] >= cut], depth - 1, pick, columns))


def chance(tree, x):
    """The share of the leaf's subscribers who cancelled."""
    while len(tree) == 4:
        tree = tree[2] if x[tree[0]] < tree[1] else tree[3]
    return tree[0] / tree[1]


def says(tree, x):
    """The tree's vote: 1 (cancels) if more than half of its leaf did."""
    return int(2 * chance(tree, x) > 1)


def forest(X, Y, trees, seed, size=2):
    """`trees` trees, each on its own draw of the rows, with `size` random columns at each question;
    each tree comes with the rows it never drew."""
    rng, n, found = random.Random(seed), len(X), []
    for _ in range(trees):
        rows = [rng.randrange(n) for _ in range(n)]
        out = sorted(set(range(n)) - set(rows))
        found.append((grow(X, Y, rows, pick=lambda: rng.sample(range(5), size)), out))
    return found


SETS, TREES = 24, 99
VX, VY = draw(777, 500)  # 500 new subscribers, the same for every forest
ODD = list(range(1, TREES + 1, 2))
chances, wrong = [], []  # for each set of 300 subscribers, and each number of trees
for s in range(SETS):
    X, Y = draw(100 + s, 300)
    rng, total = random.Random(500 + s), [0.0] * 500
    by_count, mistakes = [], []
    for b in range(1, TREES + 1):
        rows = [rng.randrange(300) for _ in range(300)]
        tree = grow(X, Y, rows, pick=lambda: rng.sample(range(5), 2))
        total = [t + chance(tree, x) for t, x in zip(total, VX)]
        if b % 2:
            by_count.append([t / b for t in total])
            mistakes.append(sum((t / b > 0.5) != y for t, y in zip(total, VY)) / 500)
    chances.append(by_count)
    wrong.append(mistakes)
variance = [statistics.mean(statistics.pvariance([chances[s][k][j] for s in range(SETS)]) for j in range(500)) for k in range(len(ODD))]
share = [statistics.mean(wrong[s][k] for s in range(SETS)) for k in range(len(ODD))]
at = lambda values, b: values[ODD.index(b)]
assert [round(at(variance, b), 4) for b in (1, 3, 11, 31, 99)] == [0.1368, 0.0562, 0.0274, 0.0202, 0.0177]
assert [round(at(share, b), 3) for b in (1, 3, 11, 31, 99)] == [0.28, 0.244, 0.221, 0.214, 0.207]
assert at(variance, 99) < at(variance, 51) < at(variance, 31)  # still falling at 99, but slowly: 0.0202, 0.0185, 0.0177
assert max(share[ODD.index(31):]) - min(share[ODD.index(31):]) < 0.012  # after 31 trees the share wrong stays within 1.2 points
assert max(share[ODD.index(31):]) <= at(share, 11)  # and never again as high as with 11


def curve(values):
    return [(b, v) for b, v in zip(ODD, values)]


still(
    "Averaged over 24 training sets of 300: with more trees the variance falls, to 0.0177 at 99, and the share wrong flattens.",
    column(
        plot(("trees", 1, 99), ("variance of chance", 0, 0.14), points=[point(99, variance[-1], mark="now")], lines=[line(curve(variance), name="variance", mark="now")]),
        title="the answer's variance",
        note="0.137 for one tree, 0.027 for 11, 0.018 for 99.",
    ),
    column(
        plot(("trees", 1, 99), ("share wrong", 0, 0.3), points=[point(99, share[-1], mark="now")], lines=[line(curve(share), name="wrong", mark="now")]),
        title="the share wrong, 500 new subscribers",
        note="28.0% for one tree, 22.1% for 11, 20.7% for 99.",
    ),
)
