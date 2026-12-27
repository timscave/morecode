"""Learning curves: the error of a straight line and of a curve of degree 9 as the bikes they are fitted to grow from 12 to 200."""

import random
import statistics

from visuals import column, curves, still


def rule(age):
    """The assumed way road bikes lose their price: fast at first, then slower."""
    return 100 + 520 * 0.7**age


def sold(rng, n):
    """n bikes sold, their ages spread over 1 to 12 years, each at the rule's price plus a random
    miss of about €30, to a multiple of €5."""
    ages = [round(rng.uniform(1 + 11 * i / n, 1 + 11 * (i + 1) / n), 1) for i in range(n)]
    return ages, [round((rule(age) + rng.gauss(0, 30)) / 5) * 5 for age in ages]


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


def terms(age, degree):
    u = (age - 7.5) / 7.5  # the age as a number from −1 to 1, so that its powers stay of a size
    return [u**k for k in range(degree + 1)]


def fit(data, degree):
    """The weights of the curve of that degree with the smallest mean squared error on the data."""
    rows = [terms(age, degree) for age in data[0]]
    k = degree + 1
    a = [[sum(r[i] * r[j] for r in rows) for j in range(k)] for i in range(k)]
    v = [sum(r[i] * y for r, y in zip(rows, data[1])) for i in range(k)]
    return solve(a, v)


def predict(weights, age):
    return sum(w * t for w, t in zip(weights, terms(age, len(weights) - 1)))


def rmse(weights, data):
    return (sum((predict(weights, a) - y) ** 2 for a, y in zip(*data)) / len(data[0])) ** 0.5


def sets(n, count=100):
    """`count` sets of n bikes, each fitted by itself. The same n always gives the same sets."""
    rng = random.Random(n)
    return [sold(rng, n) for _ in range(count)]


VALID = sold(random.Random(0), 2_000)  # 2,000 new bikes, to measure what a fit does on bikes it has not seen


SIZES = [12, 16, 24, 32, 48, 64, 100, 150, 200]


def errors(degree, n):
    """The median, over 100 sets of n bikes, of the error on the n bikes and on the 2,000 new ones."""
    fits = [(s, fit(s, degree)) for s in sets(n)]
    return statistics.median(rmse(w, s) for s, w in fits), statistics.median(rmse(w, VALID) for s, w in fits)


found = {d: {n: errors(d, n) for n in SIZES} for d in (1, 9)}
train = {d: {n: found[d][n][0] for n in SIZES} for d in found}
valid = {d: {n: found[d][n][1] for n in SIZES} for d in found}
assert [round(valid[1][n]) for n in (12, 100, 200)] == [52, 51, 51] and [round(train[1][n]) for n in (12, 100, 200)] == [47, 51, 50]
assert [round(valid[9][n]) for n in (12, 100, 200)] == [125, 31, 31]
assert [round(train[9][n]) for n in (12, 100, 200)] == [10, 28, 29]
assert valid[9][12] > 4 * train[9][100] and abs(valid[1][200] - train[1][200]) < 2  # the gap of the curve is closed by data, the line's is not one


def knots(values):
    """A line through the error at each size, straight between two of them."""
    def f(n):
        low = max(s for s in SIZES if s <= n)
        high = min(s for s in SIZES if s >= n)
        return values[low] if high == low else values[low] + (n - low) / (high - low) * (values[high] - values[low])
    return f


def column_of(degree, title, note):
    lines = {"training": knots(train[degree]), "validation": knots(valid[degree]), "floor": lambda n: 30}
    return column(curves(("bikes to fit", 200), ("RMSE (€)", 150), lines, begin=12, now="validation"), title=title, note=note)


still(
    "Each size is the median of 100 sets, measured on 2,000 new bikes. More bikes leave the line where it is, and close the curve's gap.",
    column_of(1, "A straight line", "On 12 bikes: €47 on them, €52 on new ones. On 200: €50 and €51."),
    column_of(9, "A curve of degree 9", "On 12 bikes: €10 and €125. On 100: €28 and €31. On 200: €29 and €31."),
)
