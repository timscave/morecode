"""A curve of degree 9 through twelve recipes' ratings swings wildly; a penalty on its weights calms it,
and too much of one flattens it."""

import random

from visuals import line, plot, point, step

rng = random.Random(66)
DEGREE = 9
AXES = ("cooking time (min)", 5, 65), ("stars", 1, 5)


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


fits = {s: ridge(TRAIN, s) for s in (0, 0.0001, 0.01, 0.1, 10)}
assert round(mse(fits[0], TRAIN), 3) == 0.001 and round(squares(fits[0])) == 1_115_769
assert [round(squares(fits[s]), 1) for s in (0.0001, 0.01, 0.1)] == [28.6, 1.6, 0.4]
assert [round(mse(fits[s], TRAIN), 3) for s in (0.0001, 0.01, 0.1, 10)] == [0.009, 0.027, 0.071, 0.211]
assert min(predict(fits[0], m / 4) for m in range(40, 261)) < -200  # far off the chart
assert abs(predict(fits[10], 10) - predict(fits[10], 65)) < 0.05  # nearly flat
assert round(sum(TRAIN[1]) / 12, 2) == 3.86
assert max(range(10, 66), key=lambda m: predict(fits[0.1], m)) == 38


def picture(strength):
    return plot(
        *AXES,
        points=[point(m, y) for m, y in zip(*TRAIN)],
        lines=[line(lambda m: predict(fits[strength], m), name=f"λ = {strength:g}" if strength else None, mark="now")],
    )


step(
    "Twelve Potlark recipes. With no penalty, a curve of degree 9 misses them by 0.001 (MSE) but swings off the chart.",
    picture(0),
)
step("λ = 0.0001: the squared weights add up to 28.6 instead of 1.1 million, and the swings shrink.", picture(0.0001))
step("λ = 0.01: the squares add up to 1.6. The curve still bends towards single recipes.", picture(0.01))
step("λ = 0.1: a calm hump, highest at 38 minutes. Its error on these twelve rises to 0.071.", picture(0.1))
step("λ = 10: far too much. Every weight is near 0, and the curve is flat at about the average, 3.86 stars.", picture(10))
