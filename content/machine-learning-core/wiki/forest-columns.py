"""With every column to choose from, a forest's trees all start with the same question. With 2 random
columns at each question they start with different ones, and agree less: their mistakes overlap less."""

import itertools
import random

from visuals import column, records, still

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


def roots(trees):
    return [sum(t[0] == c for t, _ in trees) for c in range(5)]


TX, TY = draw(31, 300)
assert sum(TY) == 108  # 108 of the 300 cancelled, 36%: a sample picked for the lesson, not 1 in 10
every, some = forest(TX, TY, 100, 7, 5), forest(TX, TY, 100, 7, 2)
all_roots, some_roots = roots(every), roots(some)
assert all_roots == [65, 34, 1, 0, 0] and some_roots == [46, 30, 13, 11, 0]

VX, VY = draw(32, 1000)  # 1,000 other subscribers, to see how often two trees agree


def study(size, s):
    """For one training set of 300: how often two trees agree, and how many of the 1,000 a forest of 51
    gets wrong."""
    f = forest(*draw(40 + s, 300), 51, 7 + s, size)
    votes = [[says(t, x) for x in VX] for t, _ in f]
    pairs = list(itertools.combinations(range(0, 51, 5), 2))
    agree = sum(sum(a == b for a, b in zip(votes[i], votes[j])) / 1000 for i, j in pairs) / len(pairs)
    wrong = sum((2 * sum(v[k] for v in votes) > 51) != VY[k] for k in range(1000))
    return agree, wrong


many = {size: [study(size, s) for s in range(6)] for size in (5, 2)}
agrees = {size: sum(a for a, _ in many[size]) / 6 for size in many}
assert [round(agrees[s], 3) for s in (5, 2)] == [0.76, 0.724]
assert all(a2 < a5 for (a5, _), (a2, _) in zip(many[5], many[2]))  # trees agree less in all 6 training sets
assert sum(w2 < w5 for (_, w5), (_, w2) in zip(many[5], many[2])) == 5  # and the forest is better in 5 of 6

NAMES_ = ["weeks away", "stars", "late boxes", "subscribed", "recipes"]
rows = [[NAMES_[c], all_roots[c], some_roots[c]] for c in range(5)]
still(
    "The first question of each of 100 trees grown on 300 subscribers: with all 5 columns, 3 of them; with 2 random, 4.",
    column(records(["column", "all 5", "2 of 5"], rows, focus="2 of 5"), title="trees that start with each column"),
)
