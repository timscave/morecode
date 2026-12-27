"""A tree never saw about 37% of the subscribers. Those subscribers test it for free: each subscriber is
voted on only by the trees that left them out, which is an honest guess for the whole forest."""

import random
import statistics

from visuals import column, records, step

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


def study(seed, trees=100):
    """A forest on 400 subscribers: the share it gets wrong out of bag, and on 1,000 new ones."""
    X, Y = draw(seed, 400)
    f = forest(X, Y, trees, seed)
    out_votes = []
    for i in range(400):
        votes = [says(t, X[i]) for t, out in f if i in out]
        out_votes.append(votes)
    oob = sum((2 * sum(v) > len(v)) != Y[i] for i, v in enumerate(out_votes) if v) / sum(1 for v in out_votes if v)
    VX, VY = draw(seed + 1000, 1000)
    valid = sum((2 * sum(says(t, x) for t, _ in f) > trees) != y for x, y in zip(VX, VY)) / 1000
    return f, X, Y, out_votes, oob, valid


f, X, Y, out_votes, oob, valid = study(51)
assert sum(1 for v in out_votes if not v) == 0  # every one of the 400 was left out by some tree
assert round(sum(len(v) for v in out_votes) / 400 / 100, 3) == 0.367  # of the trees leave one subscriber out, as (399/400)^400 says
assert round((399 / 400) ** 400, 3) == 0.367
assert (round(oob * 400), round(valid * 1000)) == (91, 253)  # 91 of 400 wrong out of bag; 253 of 1,000 new ones

# One forest says little, so the page also gives what 40 other training sets of 400 showed. They take about
# 20 seconds, so their numbers are kept here, in points of the new-subscriber share minus the
# out-of-bag one: the mean size of the gap, the largest, in how many sets it is above 0, and its mean.
# SETS = 40 works them out again; two sets check that they fall inside them.
SIZE, LARGEST, ABOVE, MEAN = 2.2, 5.2, 24, 0.4
SETS = 2
many = [study(s) for s in range(60, 60 + SETS)]
gaps = [(m[5] - m[4]) * 100 for m in many]
assert all(round(abs(g), 1) <= LARGEST for g in gaps), gaps
if SETS == 40:
    assert (round(sum(abs(g) for g in gaps) / 40, 1), round(max(abs(g) for g in gaps), 1)) == (SIZE, LARGEST), gaps
    assert (sum(g > 0 for g in gaps), round(sum(gaps) / 40, 1)) == (ABOVE, MEAN), gaps

SHOWN = range(6)  # subscribers 4001 to 4006
COLS = ["id", "out", "say yes", "vote", "truth"]


def table(columns, marks=False):
    rows = []
    for i in SHOWN:
        votes = out_votes[i]
        yes = sum(votes)
        vote = "yes" if 2 * yes > len(votes) else "no"
        cells = [4001 + i, len(votes), yes, vote, "yes" if Y[i] else "no"]
        rows.append([c if k < columns else "·" for k, c in enumerate(cells)])
    right = [i for i in SHOWN if marks and (2 * sum(out_votes[i]) > len(out_votes[i])) == bool(Y[i])]
    wrong = [i for i in SHOWN if marks and i not in right]
    return records(COLS, rows, focus=COLS[min(columns, 5) - 1] if columns > 1 else None, done=right, bad=wrong)


assert [r[1:] for r in table(5, True)["rows"]] == [["37", "11", "no", "no"], ["33", "3", "no", "no"], ["29", "5", "no", "no"], ["31", "30", "yes", "yes"], ["43", "8", "no", "no"], ["36", "12", "no", "no"]]
step("A forest of 100 trees on 400 subscribers. Six of them are shown. Each tree drew its own 400.", table(1))
step("Subscriber 4001 was left out by 37 of the 100 trees. 4004 by 31.", table(2))
step("Only those trees vote on 4001: 11 of the 37 say cancels. For 4004: 30 of 31.", table(3))
step("The vote of the trees that never saw them: no for 4001, yes for 4004.", table(4))
step("Right for all six. Over all 400: 91 wrong out of bag, 22.8%. On 1,000 new subscribers: 253 wrong, 25.3%.", table(5, True))
