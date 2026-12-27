"""The same method fitted to 200 different sets of twelve bikes: bias is how far their average is from the rule, variance how much they differ."""

import random
import statistics

from visuals import column, line, plot, still

AXES = ("age (years)", 0, 15), ("price (€)", 0, 600)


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


SETS = sets(12, 200)  # 200 sets of twelve bikes: the same method is fitted to each
AGES = [1 + i / 4 for i in range(33)]  # 1 to 9 years: every line ends where its name has room, to the right of the plot


def spread(degree, age):
    """The rule's price, the mean of the 200 fits' predictions, and how much they differ (their standard deviation)."""
    predictions = [predict(fit(s, degree), age) for s in SETS]
    return rule(age), statistics.mean(predictions), statistics.pstdev(predictions)


def column_of(degree, title):
    weights = [fit(s, degree) for s in SETS]
    average = [(a, statistics.mean(predict(w, a) for w in weights)) for a in AGES]
    fits = [line([(a, predict(w, a)) for a in AGES], dashed=True) for w in weights[:5]]
    truth, mean, sd = spread(degree, 2)
    note = f"At 2 years: the rule is €{truth:.0f}, the 200 fits average €{mean:.0f} and differ by €{sd:.0f}."
    # The rule goes on to 12 years, past the fits and their mean, so that the two names stand apart at the right.
    picture = plot(*AXES, lines=[*fits, line([(a, rule(a)) for a in AGES + [10, 11, 12]], name="rule"), line(average, name="mean", mark="now")])
    return column(picture, title=title, note=note)


line_rule, line_mean, line_sd = spread(1, 2)
wild_rule, wild_mean, wild_sd = spread(9, 2)
assert (round(line_rule), round(line_mean), round(line_sd)) == (355, 309, 17)
assert (round(wild_rule), round(wild_mean), round(wild_sd)) == (355, 350, 116)

still(
    "The same method on 200 different sets of twelve bikes: five fits (dashed), their mean and the rule. The line is biased; degree 9 varies.",
    column_of(1, "A straight line"),
    column_of(9, "A curve of degree 9"),
)
