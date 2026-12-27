"""Two importances of a forest's columns. Impurity importance counts what each column took off the Gini
while the trees grew, so a column with many values, even one with no effect, gets a share. Permutation
importance shuffles a column on new subscribers and sees how much worse the forest gets."""

import random

from visuals import column, records, still

WEEKS, SHARE = range(9), [30, 20, 14, 10, 8, 6, 5, 4, 3]  # an assumed spread of weeks since the last box
NAMES = ["weeks away", "stars", "late boxes", "subscribed", "recipes", "signup minute"]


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
    return (away, stars, late, weeks, recipes, rng.randrange(1440)), int(rng.random() < p)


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


GAIN = [0.0] * 6  # what each column has taken off the Gini, over all the questions asked


def grow(X, Y, idx, depth=99, pick=None, columns=range(6)):
    """A tree: a leaf is (cancels, size), a question (column, cut, yes, no). `pick()` gives the columns
    to try at each question, as a forest does; every row of `idx` counts, a row drawn twice twice."""
    cancels = sum(Y[i] for i in idx)
    if depth == 0 or cancels in (0, len(idx)):
        return (cancels, len(idx))
    best = best_cut(X, Y, idx, pick() if pick else columns)
    if best is None:
        return (cancels, len(idx))
    score, c, cut = best
    GAIN[c] += len(idx) * (gini(cancels, len(idx)) - score)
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
        found.append((grow(X, Y, rows, pick=lambda: rng.sample(range(6), size)), out))
    return found


def study(s):
    """A forest of 100 trees on 1,000 subscribers: each column's share of the impurity importance, and
    the rise in the share wrong on 1,000 new ones when the column is shuffled (mean of 5 shuffles)."""
    X, Y = draw(61 + 10 * s, 1000)
    VX, VY = draw(62 + 10 * s, 1000)
    GAIN[:] = [0.0] * 6
    f = forest(X, Y, 100, 5 + s, 2)
    share = [g / sum(GAIN) for g in GAIN]

    def wrong(rows):
        return sum((sum(chance(t, x) for t, _ in f) / 100 > 0.5) != y for x, y in zip(rows, VY)) / 1000

    base, rng, rise = wrong(VX), random.Random(9 + s), []
    for c in range(6):
        rises = []
        for _ in range(5):
            shuffled = [x[c] for x in VX]
            rng.shuffle(shuffled)
            rises.append(wrong([x[:c] + (v,) + x[c + 1 :] for x, v in zip(VX, shuffled)]) - base)
        rise.append(sum(rises) / 5)
    return share, rise, base, len({x[5] for x in X})


# One forest says little, so the page also gives what 30 draws of the data and the forest showed (the first
# is the one drawn). They take about 2 minutes, so their numbers are kept here: for a column, the
# lowest and highest share of the impurity, then the typical and the largest effect of shuffling, in
# points. RUNS = 30 works them out again; one run checks that it falls inside them.
LONG = {5: (16, 20, 0.5, 1.5), 3: (15, 19, 0.6, 1.6)}  # signup minute, weeks subscribed
RUNS = 1
runs = [study(s) for s in range(RUNS)]
share, rise, base, minutes = runs[0]
assert [round(100 * v) for v in share] == [25, 29, 6, 18, 3, 19]
assert [round(100 * v, 1) for v in rise] == [14.1, 9.1, 0.5, -1.0, -0.4, 0.8]
assert round(100 * base, 1) == 21.8 and minutes == 731  # 731 different minutes among 1,000 subscribers

for sh, ri, _, _ in runs:
    assert sh[4] < 0.031 and sh[0] + sh[1] > 0.5 and ri[0] > 0.11 and ri[1] > 0.07  # recipes about 3%; weeks and stars lead
for c, (low, high, typical, largest) in LONG.items():
    shares, moves = [round(100 * sh[c]) for sh, _, _, _ in runs], [abs(100 * ri[c]) for _, ri, _, _ in runs]
    assert low <= min(shares) and max(shares) <= high and round(max(moves), 1) <= largest
    if RUNS == 30:
        assert (min(shares), max(shares), round(max(moves), 1)) == (low, high, largest)
        assert round((sum(m * m for m in moves) / 30) ** 0.5, 1) == typical

NAMES_ = ["weeks away", "stars", "late boxes", "subscribed", "recipes", "signup minute"]
impurity = [[n, f"{round(100 * v)}%"] for n, v in zip(NAMES_, share)]
permuted = [[n, f"{100 * v:+.1f}".replace("-", "−")] for n, v in zip(NAMES_, rise)]
still(
    "Signup minute has no effect, yet takes 19% of the impurity importance; shuffling it costs 0.8 points.",
    column(records(["column", "impurity"], impurity, now=5), title="share of the Gini taken off"),
    column(records(["column", "points"], permuted, now=5), title="shuffled: rise in share wrong"),
)
