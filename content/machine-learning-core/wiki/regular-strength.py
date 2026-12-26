"""The penalty's strength is chosen on twelve recipes kept aside: the error on them falls, then rises
again as the curve gets too flat."""

import random

from visuals import line, plot, point, step

rng = random.Random(66)
DEGREE = 9
AXES = ("log₁₀ λ", -5, 3), ("mean squared error", 0, 0.6)


def liked(minutes):
    """The assumed rule behind the made-up ratings: best around 38 minutes."""
    return 4.3 - 1.6 * ((minutes - 38) / 30) ** 2


def recipes(n):
    minutes = sorted(rng.sample(range(10, 66), n))
    return minutes, [round(liked(m) + rng.gauss(0, 0.25), 1) for m in minutes]


TRAIN = recipes(12)  # the twelve recipes the curve is fitted to
VALID = recipes(12)  # twelve others, kept aside to choose the penalty


def features(m):
    u = (m - 37.5) / 27.5  # minutes as a number from −1 to 1
    return [u**k for k in range(1, DEGREE + 1)]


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


def ridge(data, strength):
    """The bias and the 9 weights with the smallest mean squared error + strength × the sum of the
    squared weights. The bias is not penalized."""
    xs = [[1] + features(m) for m in data[0]]
    n, k = len(xs), DEGREE + 1
    a = [[sum(x[i] * x[j] for x in xs) / n + (strength if i == j > 0 else 0) for j in range(k)] for i in range(k)]
    v = [sum(x[i] * y for x, y in zip(xs, data[1])) / n for i in range(k)]
    return solve(a, v)


def predict(wb, m):
    return wb[0] + sum(w * f for w, f in zip(wb[1:], features(m)))


def mse(wb, data):
    return sum((predict(wb, m) - y) ** 2 for m, y in zip(*data)) / len(data[0])


def squares(wb):
    return sum(w * w for w in wb[1:])




def errors(exponent):
    wb = ridge(TRAIN, 10**exponent)
    return mse(wb, TRAIN), mse(wb, VALID)


TRIED = [-4, -3, -2, -1, 0]  # λ = 0.0001, 0.001, 0.01, 0.1 and 1
found = {e: errors(e) for e in TRIED}
assert [round(found[e][1], 3) for e in TRIED] == [0.522, 0.259, 0.105, 0.079, 0.23]
best = min(TRIED, key=lambda e: found[e][1])
assert best == -1 and round(found[best][0], 3) == 0.071
assert all(found[a][0] < found[c][0] for a, c in zip(TRIED, TRIED[1:]))  # training error only rises
assert (round(found[-4][0], 3), round(found[0][0], 3)) == (0.009, 0.178)
# A finer search, four steps to each ten times, finds a little lower near λ = 0.06.
fine = min((e / 4 for e in range(-20, 5)), key=lambda e: errors(e)[1])
assert fine == -1.25 and round(10**fine, 2) == 0.06 and round(errors(fine)[1], 3) == 0.074
CURVES = [line(lambda e: errors(e)[0], name="training"), line(lambda e: errors(e)[1], name="validation", mark="now")]


def picture(e, mark="now"):
    label = f"{found[e][1]:.3f}"
    return plot(*AXES, points=[point(e, found[e][1], label=label, mark=mark)], lines=CURVES)


step("λ = 0.0001: on the twelve recipes kept aside, the curve's mean squared error is **0.522**.", picture(-4))
step("λ = 0.001: **0.259** on the validation recipes. The error on the training recipes rises a little.", picture(-3))
step("λ = 0.01: **0.105**. A calmer curve guesses better for recipes it was not fitted to.", picture(-2))
step("λ = 1: **0.230**. The curve is too flat now, and the validation error rises again.", picture(0))
step("Of the five tried, λ = **0.1** has the lowest validation error, 0.079. It is the one kept.", picture(-1, mark="done"))
