"""Double descent: a price model fitted to 20 listings, as the number of weights grows from 1 past 20 to 200."""

import math
import random
import statistics

from visuals import column, line, plot, point, still

LISTINGS, NUMBERS, REPEATS, TESTS = 20, 200, 30, 200
SCALE, NOISE = 100, 0.5  # a price in hundreds of euros: the label has a miss of 0.5, €50, on every listing
MATTER = [1 / (j + 1) for j in range(NUMBERS)]  # how much each of the 200 numbers matters: the first most
WEIGHTS = list(range(1, 21)) + list(range(22, 41, 2)) + list(range(45, 101, 5)) + [120, 140, 160, 180, 200]


def solve(a, v):
    n = len(v)
    rows = [r[:] + [x] for r, x in zip(a, v)]
    for c in range(n):
        top = max(range(c, n), key=lambda r: abs(rows[r][c]))
        rows[c], rows[top] = rows[top], rows[c]
        for r in range(n):
            if r != c:
                f = rows[r][c] / rows[c][c]
                rows[r] = [x - f * y for x, y in zip(rows[r], rows[c])]
    return [rows[i][n] / rows[i][i] for i in range(n)]


def one_run(seed):
    """Fit the first p numbers of 20 listings, for each p: the fewest weights are least squares, as many or
    more are the weights of the smallest size that still pass through every listing."""
    rng = random.Random(seed)
    train = [[rng.gauss(0, 1) for _ in range(NUMBERS)] for _ in range(LISTINGS)]
    label = [sum(m * x for m, x in zip(MATTER, row)) + rng.gauss(0, NOISE) for row in train]
    test = [[rng.gauss(0, 1) for _ in range(NUMBERS)] for _ in range(TESTS)]
    truth = [sum(m * x for m, x in zip(MATTER, row)) for row in test]
    gram = [[0.0] * LISTINGS for _ in range(LISTINGS)]  # the listings' products of their first p numbers
    cross = [[0.0] * LISTINGS for _ in range(TESTS)]  # the same between each test listing and each training one
    on_train, on_test = {}, {}
    for p in range(1, NUMBERS + 1):
        j = p - 1
        for i in range(LISTINGS):
            for k in range(LISTINGS):
                gram[i][k] += train[i][j] * train[k][j]
        for t in range(TESTS):
            for i in range(LISTINGS):
                cross[t][i] += test[t][j] * train[i][j]
        if p not in WEIGHTS:
            continue
        if p < LISTINGS:
            a = [[sum(train[r][u] * train[r][v] for r in range(LISTINGS)) + (1e-9 if u == v else 0) for v in range(p)] for u in range(p)]
            w = solve(a, [sum(train[r][u] * label[r] for r in range(LISTINGS)) for u in range(p)])
            fitted = [sum(w[u] * train[r][u] for u in range(p)) for r in range(LISTINGS)]
            guess = [sum(w[u] * test[t][u] for u in range(p)) for t in range(TESTS)]
        else:
            alpha = solve([[gram[i][k] + (1e-9 if i == k else 0) for k in range(LISTINGS)] for i in range(LISTINGS)], label)
            fitted = label
            guess = [sum(alpha[i] * cross[t][i] for i in range(LISTINGS)) for t in range(TESTS)]
        on_train[p] = (sum((f - y) ** 2 for f, y in zip(fitted, label)) / LISTINGS) ** 0.5 * SCALE
        on_test[p] = (sum((g - y) ** 2 for g, y in zip(guess, truth)) / TESTS + NOISE**2) ** 0.5 * SCALE
    return on_train, on_test


runs = [one_run(seed) for seed in range(REPEATS)]
train = {p: statistics.median(r[0][p] for r in runs) for p in WEIGHTS}
valid = {p: statistics.median(r[1][p] for r in runs) for p in WEIGHTS}
best = min((p for p in WEIGHTS if p < LISTINGS), key=lambda p: valid[p])
peak = max(WEIGHTS, key=lambda p: valid[p])
assert (best, round(valid[best]), peak, round(valid[peak])) == (6, 72, 20, 372)
assert [round(valid[p]) for p in (30, 50, 100, 200)] == [120, 120, 127, 131]
assert [round(train[p]) for p in (1, 10, 19, 20)] == [91, 39, 7, 0] and all(train[p] < 1e-3 for p in WEIGHTS if p >= LISTINGS)
assert valid[best] < valid[50] < valid[peak] / 3  # the second descent falls a long way, and ends above the first best

x = math.log10
still(
    f"Weights 1 to 200, fitted to 20 listings. Validation error: €{valid[best]:.0f} at 6, €{valid[peak]:.0f} at 20, €{valid[50]:.0f} at 50. Training error is 0 from 20.",
    column(
        plot(
            ("log₁₀ of the weights", 0, 2.4),
            ("RMSE (€)", 0, 400),
            points=[point(x(best), valid[best], mark="now"), point(x(peak), valid[peak], mark="now"), point(x(50), valid[50], mark="now")],
            lines=[
                line([(x(p), valid[p]) for p in WEIGHTS], name="validation", mark="now"),
                line([(x(p), train[p]) for p in WEIGHTS], name="training"),
                line([(x(LISTINGS), 0), (x(LISTINGS), 400)], name="20 listings", dashed=True),
            ],
        ),
        title="Error against the number of weights",
    ),
)
