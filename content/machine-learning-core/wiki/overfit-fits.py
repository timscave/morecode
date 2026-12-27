"""One set of twelve road bikes, fitted by a straight line, a curve and a wild curve; then twelve new bikes arrive, all inside the ages of the twelve."""

import random

from visuals import line, plot, point, step

AXES = ("age (years)", 0, 13), ("price (€)", 0, 800)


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


import statistics


def draw(seed):
    """Twelve bikes to fit the curves to and twelve that arrive later, for a seed."""
    rng = random.Random(seed)
    return sold(rng, 12), sold(rng, 12)


def inside(train, new):
    """Every new bike is between the youngest and the oldest of the twelve: no curve is asked about an age it has not seen."""
    return min(train[0]) <= min(new[0]) and max(new[0]) <= max(train[0])


DEGREES = {"line": 1, "curve": 3, "wild": 9}


def errors(train, new):
    weights = {name: fit(train, d) for name, d in DEGREES.items()}
    return weights, {name: (rmse(w, train), rmse(w, new)) for name, w in weights.items()}


SEED = 1262
TRAIN, NEW = draw(SEED)  # the twelve bikes the curves are fitted to, and twelve that arrive later
assert len(set(TRAIN[0])) == 12 and inside(TRAIN, NEW)
WEIGHTS, measured = errors(TRAIN, NEW)
ON_TRAIN = {name: round(e[0]) for name, e in measured.items()}
ON_NEW = {name: round(e[1]) for name, e in measured.items()}
assert ON_TRAIN == {"line": 48, "curve": 26, "wild": 10}
assert ON_NEW == {"line": 51, "curve": 33, "wild": 50}

# Is this draw typical? Over the draws of the first 3,000 seeds whose new bikes are all inside the ages of the twelve,
# each of the six numbers is between the quartiles of that number: the middle half of the draws.
every = [errors(*draw(seed))[1] for seed in range(1, 3001) if inside(*draw(seed))]
assert len(every) > 800
for name in DEGREES:
    for k, got in ((0, ON_TRAIN[name]), (1, ON_NEW[name])):
        low, _, high = statistics.quantiles([e[name][k] for e in every], n=4)
        assert low <= got <= high, (name, k, got, low, high)
assert ON_TRAIN["wild"] < ON_TRAIN["curve"] < ON_NEW["curve"] < ON_NEW["wild"] + 1  # the curve of degree 9 learned its twelve, and its error on new bikes is higher


def picture(name=None, gaps=False, new=False):
    points = [point(a, y, "sold") for a, y in zip(*TRAIN)]
    drawn = []
    if new:
        points += [point(a, y, "new") for a, y in zip(*NEW)]
    if name:
        w = WEIGHTS[name]
        ages = [1 + i / 4 for i in range(45)]  # 1 to 12 years
        drawn.append(line([(a, predict(w, a)) for a in ages], name="ŷ", mark="now"))
        if gaps:
            drawn += [line([(a, y), (a, predict(w, a))], dashed=True) for a, y in zip(*NEW)]
    return plot(*AXES, points=points, lines=drawn, groups=("sold", "new"))


step("Twelve road bikes of one model, sold on Cranklet, by age and price.", picture())
step(f"A straight line, with 2 weights, misses these twelve by €{ON_TRAIN['line']} (RMSE): the prices bend.", picture("line"))
step(f"A curve of degree 3, with 4 weights, follows the bend: €{ON_TRAIN['curve']} on these twelve.", picture("curve"))
step(f"A curve of degree 9, with 10 weights, is nearly through them: €{ON_TRAIN['wild']}, and it swings between.", picture("wild"))
step(f"Twelve more bikes sell, inside those ages. The swinging curve is off by €{ON_NEW['wild']} on them, and was €{ON_TRAIN['wild']}.", picture("wild", gaps=True, new=True))
step(f"The curve of degree 3 is off by €{ON_NEW['curve']} on the new bikes, and was €{ON_TRAIN['curve']} on the old ones.", picture("curve", gaps=True, new=True))
step(f"The straight line is off by €{ON_NEW['line']} on the new bikes, and was €{ON_TRAIN['line']} on the old: both high.", picture("line", gaps=True, new=True))
