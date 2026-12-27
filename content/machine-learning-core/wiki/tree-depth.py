"""How deep a tree should grow is chosen on a validation set, never on the training set, and is scored
once on a test set. A minimum leaf size curbs a deep tree too."""

import random

from visuals import line, plot, point, column, still

WEEKS, SHARE = range(9), [30, 20, 14, 10, 8, 6, 5, 4, 3]  # an assumed spread of weeks since the last box
AXES = ("depth of the tree", 1, 14), ("share wrong", 0, 0.35)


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


def draw(seed, n=3000):
    rng = random.Random(seed)
    rows = [subscriber(rng) for _ in range(n)]
    return [x for x, _ in rows], [y for _, y in rows]


def gini(cancels, n):
    return 2 * (cancels / n) * (1 - cancels / n)


def grow(X, Y, idx, depth, leaf):
    """A tree `depth` questions deep whose leaves hold at least `leaf` subscribers: a leaf is (the
    answer, the cancels, the size), a question (column, cut, yes, no)."""
    cancels = sum(Y[i] for i in idx)
    if depth == 0 or cancels in (0, len(idx)):
        return (int(2 * cancels > len(idx)),)
    best = None
    for column_ in range(5):
        order = sorted(idx, key=lambda i: X[i][column_])
        left_cancels = 0
        for k, i in enumerate(order[:-1]):
            left_cancels += Y[i]
            a, b = X[i][column_], X[order[k + 1]][column_]
            nl = k + 1
            if a != b and nl >= leaf and len(idx) - nl >= leaf:
                score = (nl * gini(left_cancels, nl) + (len(idx) - nl) * gini(cancels - left_cancels, len(idx) - nl)) / len(idx)
                if best is None or score < best[0] - 1e-12:
                    best = (score, column_, (a + b) / 2)
    if best is None:
        return (int(2 * cancels > len(idx)),)
    _, c, cut = best
    yes = grow(X, Y, [i for i in idx if X[i][c] < cut], depth - 1, leaf)
    no = grow(X, Y, [i for i in idx if X[i][c] >= cut], depth - 1, leaf)
    return (c, cut, yes, no)


def answer(tree, spot):
    while len(tree) > 1:
        tree = tree[2] if spot[tree[0]] < tree[1] else tree[3]
    return tree[0]


def wrong(tree, data):
    return sum(answer(tree, x) != y for x, y in zip(*data)) / len(data[1])


DEPTHS = range(1, 15)


def curves(seed):
    train, valid, test = draw(seed), draw(seed + 1), draw(seed + 2)
    idx = list(range(3000))
    free = [grow(*train, idx, d, 1) for d in DEPTHS]
    held = [grow(*train, idx, d, 50) for d in DEPTHS]
    return (
        [wrong(t, train) for t in free],
        [wrong(t, valid) for t in free],
        [wrong(t, valid) for t in held],
        free,
        test,
    )


training, validation, limited, free, test = curves(21)
best = min(range(14), key=validation.__getitem__)
assert best + 1 == 3 and round(validation[best], 3) == 0.187
assert round(training[0], 3) == 0.271 and round(training[13], 3) == 0.056
assert all(a >= b for a, b in zip(training, training[1:]))  # the training error never rises
assert round(wrong(free[best], test), 3) == 0.204
assert round(limited[13], 3) == 0.192 and min(limited) < validation[13]

# One draw says little, so the page also gives what 100 other draws of the three sets showed. They take
# about a minute, so their numbers are kept here: how often each depth was picked, then the test error
# minus the validation error at that depth: its mean, its spread, and in how many draws it was above 0.
# DRAWS = 100 works them out again; two draws check that they fall inside them.
PICKED, MEAN, SPREAD, ABOVE = {3: 20, 4: 52, 5: 23, 6: 3, 7: 2}, 0.003, 0.009, 62
DRAWS = 2
chosen, gaps = [], []
for seed in range(100, 100 + 3 * DRAWS, 3):
    train, valid, held_out = draw(seed), draw(seed + 1), draw(seed + 2)
    trees = [grow(*train, list(range(3000)), d, 1) for d in DEPTHS]
    v = [wrong(t, valid) for t in trees]
    d = min(range(14), key=v.__getitem__)
    chosen.append(d + 1)
    gaps.append(wrong(trees[d], held_out) - v[d])
assert all(d in PICKED for d in chosen) and all(abs(g - MEAN) < 3 * SPREAD for g in gaps)
if DRAWS == 100:
    mean = sum(gaps) / 100
    spread = (sum((g - mean) ** 2 for g in gaps) / 99) ** 0.5
    assert {d: chosen.count(d) for d in sorted(set(chosen))} == PICKED
    assert (round(mean, 3), round(spread, 3), sum(g > 0 for g in gaps)) == (MEAN, SPREAD, ABOVE)


def each(values):
    return [(d, v) for d, v in zip(DEPTHS, values)]


still(
    "Depth 3 has the lowest validation error, 18.7%. Training keeps falling, to 5.6% at depth 14. `leaf ≥ 50` is the validation error with leaves of at least 50.",
    column(
        plot(
            *AXES,
            points=[point(3, validation[best], mark="now")],
            lines=[line(each(training), name="training"), line(each(validation), name="validation", mark="now"), line(each(limited), name="leaf ≥ 50")],
        ),
        title="3,000 subscribers to train, 3,000 to validate",
        note="Depth 3 picked on validation: 20.4% wrong on 3,000 other subscribers (test).",
    ),
)
