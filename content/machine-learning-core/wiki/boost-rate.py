"""Boosting adds trees that each correct the ones before, so it can overfit by their number: the
training error keeps falling, the validation error falls and rises. A smaller learning rate takes more
trees to get as low, and rises more slowly after."""

import random

from visuals import column, line, plot, point, still

RATES, DEPTH, TREES = (0.5, 0.1, 0.02), 3, 300
WEEKS, SHARE = range(9), [30, 20, 14, 10, 8, 6, 5, 4, 3]  # an assumed spread of weeks since the last box


def subscriber(rng):
    """One made-up subscriber: weeks away, average stars, late boxes, and the boxes (0 to 4) taken in
    the next four weeks. The rule is assumed: fewer boxes after a long time away, more with high stars."""
    away, stars = rng.choices(WEEKS, SHARE)[0], round(rng.uniform(1, 5), 1)
    late = min(rng.randint(0, 3), rng.randint(0, 3))
    mean = max(0.2, min(3.9, 3.7 - 0.35 * away + 0.3 * (stars - 3) - 0.25 * late))
    return (away, stars, late), min(4, max(0, round(rng.gauss(mean, 0.9))))


def draw(seed, n):
    rng = random.Random(seed)
    rows = [subscriber(rng) for _ in range(n)]
    return [x for x, _ in rows], [y for _, y in rows]


def small_tree(X, gaps, idx, depth, leaf=3):
    """A tree fitted to the gaps: a leaf is the mean of its gaps, a question (column, cut, yes, no),
    the cut with the lowest sum of squared errors; no leaf holds fewer than `leaf` subscribers."""
    total, n = sum(gaps[i] for i in idx), len(idx)
    if depth == 0 or n < 2 * leaf:
        return total / n
    best = None
    for c in range(3):
        order = sorted(idx, key=lambda i: X[i][c])
        left = 0.0
        for k, i in enumerate(order[:-1]):
            left += gaps[i]
            a, b = X[i][c], X[order[k + 1]][c]
            if a != b and k + 1 >= leaf and n - k - 1 >= leaf:
                score = left**2 / (k + 1) + (total - left) ** 2 / (n - k - 1)  # the larger the lower the error
                if best is None or score > best[0] + 1e-12:
                    best = (score, c, (a + b) / 2)
    if best is None:
        return total / n
    _, c, cut = best
    yes, no = [i for i in idx if X[i][c] < cut], [i for i in idx if X[i][c] >= cut]
    return (c, cut, small_tree(X, gaps, yes, depth - 1, leaf), small_tree(X, gaps, no, depth - 1, leaf))


def predict(tree, x):
    while isinstance(tree, tuple):
        tree = tree[2] if x[tree[0]] < tree[1] else tree[3]
    return tree


def boost(X, Y, rate, others):
    """TREES rounds of boosting for squared error, from the mean: the training error and the error on
    each of `others` (lists of rows) after every round, round 0 being the mean alone."""
    n, guess = len(X), [sum(Y) / len(Y)] * len(X)
    sets = [(rows, [sum(Y) / len(Y)] * len(rows[0])) for rows in others]
    error = lambda ys, gs: sum((y - g) ** 2 for y, g in zip(ys, gs)) / len(ys)
    curves = [[error(Y, guess)]] + [[error(rows[1], gs)] for rows, gs in sets]
    for _ in range(TREES):
        tree = small_tree(X, [y - g for y, g in zip(Y, guess)], list(range(n)), DEPTH)
        guess = [g + rate * predict(tree, x) for g, x in zip(guess, X)]
        sets = [(rows, [g + rate * predict(tree, x) for g, x in zip(gs, rows[0])]) for rows, gs in sets]
        curves[0].append(error(Y, guess))
        for curve, (rows, gs) in zip(curves[1:], sets):
            curve.append(error(rows[1], gs))
    return curves


X, Y = draw(1, 150)
valid, test = draw(2, 300), draw(3, 300)
runs = {rate: boost(X, Y, rate, [valid, test]) for rate in RATES}
best = {rate: min(range(TREES + 1), key=runs[rate][1].__getitem__) for rate in RATES}
summary = {r: (best[r], round(runs[r][1][best[r]], 3), round(runs[r][2][best[r]], 3), round(runs[r][0][best[r]], 3), round(runs[r][1][300], 3), round(runs[r][0][300], 3)) for r in RATES}
assert summary == {
    0.5: (3, 0.84, 0.809, 0.521, 1.429, 0.043),
    0.1: (20, 0.805, 0.814, 0.492, 1.046, 0.169),
    0.02: (101, 0.808, 0.82, 0.493, 0.886, 0.346),
}, summary
# The training error falls at every round (the first is the mean alone) for each rate.
assert all(a >= b for rate in RATES for a, b in zip(runs[rate][0], runs[rate][0][1:]))

# One draw says little, so the page also gives what 30 other draws of the three sets (train, validate,
# test) showed, each rate stopped at its lowest validation error. They take about 20 seconds, so their
# numbers are kept here: the fewest and most trees at the lowest point, the mean test error there, and
# in how many of the 90 runs the validation error is higher at 300 trees. DRAWS = 30 works them out
# again; one draw checks that it falls inside them.
SPANS, MEANS, ROSE = [(2, 8), (14, 48), (69, 237)], [0.812, 0.802, 0.803], 88
DRAWS = 1
usual = {rate: [] for rate in RATES}
for s in range(10, 10 + DRAWS):
    X2, Y2 = draw(s, 150)
    others = [draw(s + 100, 300), draw(s + 200, 300)]
    for rate in RATES:
        _, valid_curve, test_curve = boost(X2, Y2, rate, others)
        at = min(range(TREES + 1), key=valid_curve.__getitem__)
        usual[rate].append((at, test_curve[at], valid_curve[300] > valid_curve[at] + 0.01))
spans = [(min(a for a, _, _ in usual[r]), max(a for a, _, _ in usual[r])) for r in RATES]
assert all(low <= a and b <= high for (a, b), (low, high) in zip(spans, SPANS)), spans
if DRAWS == 30:
    means = [round(sum(t for _, t, _ in usual[r]) / 30, 3) for r in RATES]
    assert (spans, means) == (SPANS, MEANS), (spans, means)  # the largest rate is a little worse, not better
    assert sum(rose for r in RATES for _, _, rose in usual[r]) == ROSE

minima = [point(best[r], runs[r][1][best[r]], label=None if r == 0.5 else f"{r}", mark="now") for r in RATES]
still(
    "Validation error at three learning rates (0.5 at the top right, 0.1 and 0.02 at their lowest points). Dashed: the training error for 0.1.",
    column(
        plot(
            ("trees", 0, 300),
            ("squared error", 0, 1.6),
            points=minima,
            lines=[line(list(enumerate(runs[r][1])), name="0.5" if r == 0.5 else None, mark="now" if r == 0.1 else None) for r in RATES]
            + [line(list(enumerate(runs[0.1][0])), name="training", dashed=True)],
        ),
        title="150 subscribers to train, 300 to validate",
        note="Test, 300 other subscribers, at each minimum: 0.809, 0.814 and 0.820.",
    ),
)
