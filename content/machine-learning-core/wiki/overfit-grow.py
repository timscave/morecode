"""Training and validation error of curves of degree 1 to 9, each the median over 100 sets of twelve bikes."""

import random
import statistics

from visuals import column, line, plot, point, still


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


SETS = sets(12)  # 100 sets of twelve bikes, each fitted by itself
DEGREES = range(1, 10)

train, valid = {}, {}
for d in DEGREES:
    weights = [fit(s, d) for s in SETS]
    train[d] = statistics.median(rmse(w, s) for w, s in zip(weights, SETS))
    valid[d] = statistics.median(rmse(w, VALID) for w in weights)

assert [round(train[d]) for d in DEGREES] == [47, 28, 23, 21, 20, 18, 16, 13, 10]
assert [round(valid[d]) for d in DEGREES] == [52, 36, 35, 36, 38, 41, 47, 73, 125]
# The 2,000 new bikes have ages from 1 to 12, so a few are younger or older than every bike of a set, and a curve of high degree
# is far off there. With new bikes only from 2 to 11 years, inside the ages of every set, the same fits give much less at degree 9.
INSIDE = [(age, price) for age, price in zip(*VALID) if 2 <= age <= 11]
INSIDE = ([a for a, _ in INSIDE], [p for _, p in INSIDE])
inside_valid = {d: statistics.median(rmse(fit(s, d), INSIDE) for s in SETS) for d in (1, 3, 9)}
assert all(min(s[0]) < 2 and max(s[0]) > 11 for s in SETS)
assert [round(inside_valid[d]) for d in (1, 3, 9)] == [44, 33, 44]
assert min(DEGREES, key=lambda d: valid[d]) == 3 and all(train[d] > train[d + 1] for d in range(1, 9))


still(
    "Curves of degree 1 to 9 on twelve bikes, the median of 100 sets: training error only falls; validation error is lowest at degree 3 (ringed).",
    column(
        plot(
            ("degree", 1, 9),
            ("RMSE (€)", 0, 150),
            points=[point(3, valid[3], label="3", mark="now")],
            lines=[
                line([(d, train[d]) for d in DEGREES], name="training"),
                line([(d, valid[d]) for d in DEGREES], name="validation", mark="now"),
                line([(1, 30), (9, 30)], name="floor", dashed=True),
            ],
        ),
        title="Error against the degree",
    ),
)
