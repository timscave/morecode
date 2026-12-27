"""What helps a model that is too stiff and one that is too loose: more bikes, or another degree, measured on new bikes."""

import random
import statistics

from visuals import records, step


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


def typical(degree, n):
    """The median error on the new bikes of a curve of that degree fitted to n bikes, over 100 sets."""
    return round(statistics.median(rmse(fit(s, degree), VALID) for s in sets(n)))


start = {1: typical(1, 12), 9: typical(9, 12)}
more_bikes = {1: typical(1, 100), 9: typical(9, 100)}
degree_3 = {1: typical(3, 12), 9: typical(3, 12)}  # the same curve for both: a degree of 3 is what each changes to
assert start == {1: 52, 9: 125} and more_bikes == {1: 51, 9: 31} and degree_3[1] == 35
assert 30 <= degree_3[1] and more_bikes[9] < start[9] / 4 and abs(more_bikes[1] - start[1]) <= 1

ROWS = [
    ["12 bikes", f"{start[1]}", f"{start[9]}"],
    ["100 bikes", f"{more_bikes[1]}", f"{more_bikes[9]}"],
    ["degree 3 instead", f"{degree_3[1]}", f"{degree_3[9]}"],
]
COLS = ["RMSE (€)", "line", "degree 9"]


def picture(now=None):
    return records(COLS, ROWS, now=now)


step("A straight line and a curve of degree 9, each fitted to 12 bikes, then measured on 2,000 new ones (the median of 100 sets).", picture())
step(f"Many more bikes: the straight line stays at €{more_bikes[1]}, the curve falls from €{start[9]} to €{more_bikes[9]}.", picture(1))
step(f"A curve of degree 3 helps both: the line gains the bend (€{start[1]} to €{degree_3[1]}), the curve loses its swings.", picture(2))
