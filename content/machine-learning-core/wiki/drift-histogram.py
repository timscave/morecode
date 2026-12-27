"""A feature's histogram, this week over last month's: the tool value of Borrowbench's rentals, nine bins
of 50 euros (the last 400 and over). Last month is 280,000 rentals and a week is 70,000, drawn bin by
bin with a fixed seed. The distance is the population stability index (PSI)."""

import math
import random

from visuals import line, plot, point, step

EDGES = [0, 50, 100, 150, 200, 250, 300, 350, 400, math.inf]
MIDDLES = [25, 75, 125, 175, 225, 275, 325, 375, 425]  # the last bin is drawn at 425, for "400 and over"


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def share(garden):
    """The share of rentals in each bin. Assumed: a tool's value is lognormal, median 70 euros for most
    and 300 for the garden tools, which are `garden` of the requests: 1 in 10 in most weeks."""

    def below(v):
        if math.isinf(v):
            return 1.0
        return (1 - garden) * phi((math.log(v) - math.log(70)) / 0.55) + garden * phi((math.log(v) - math.log(300)) / 0.3) if v > 0 else 0.0

    return [below(hi) - below(lo) for lo, hi in zip(EDGES, EDGES[1:])]


def counts(rng, n, shares):
    """n rentals into bins, one binomial at a time: the same as drawing every rental and counting."""
    left, rest, out = n, 1.0, []
    for p in shares[:-1]:
        c = rng.binomialvariate(left, p / rest)
        out.append(c)
        left, rest = left - c, rest - p
    return out + [left]


def terms(last, now):
    """PSI's terms, one for each bin: (share now − share before) × ln(share now / share before)."""
    n, m = sum(last), sum(now)
    return [(b / m - a / n) * math.log((b / m) / (a / n)) for a, b in zip(last, now)]


rng = random.Random(7)
MONTH, WEEK = 280_000, 70_000
last = counts(rng, MONTH, share(0.10))
quiet = counts(rng, WEEK, share(0.10))  # a week with nothing changed
spring = counts(rng, WEEK, share(0.30))  # 3 requests in 10 are for a garden tool
assert sum(last) == MONTH and sum(quiet) == sum(spring) == WEEK
psi_quiet, psi_spring = sum(terms(last, quiet)), sum(terms(last, spring))
exact = sum(terms([round(1e9 * p) for p in share(0.10)], [round(1e9 * p) for p in share(0.30)]))
assert round(psi_quiet, 4) == 0.0001 and round(psi_spring, 2) == 0.21 and round(exact, 2) == 0.21
shares = lambda c: [100 * x / sum(c) for x in c]  # noqa: E731
assert [round(x) for x in shares(last)] == [24, 42, 16, 6, 3, 3, 2, 1, 2]
assert round(sum(shares(last)[5:])) == 8 and round(sum(shares(spring)[5:])) == 23
bins = terms(last, spring)
assert [round(t, 3) for t in bins[5:]] == [0.041, 0.041, 0.027, 0.035] and round(sum(bins[5:]), 2) == 0.14 and round(sum(bins), 2) == 0.21


def picture(now=None, gaps=False, labels=()):
    total = terms(last, now) if now else None
    lines = [line([(m, s) for m, s in zip(MIDDLES, shares(last))], name=None if now else "month")]
    if now:
        lines.append(line([(m, s) for m, s in zip(MIDDLES, shares(now))], name="week", mark="now"))
    return plot(
        ("tool value (€)", 0, 450),
        ("share of rentals (%)", 0, 50),
        points=[point(m, shares(now)[i] if now else shares(last)[i], label=f"{total[i]:.3f}" if gaps and i in labels else None) for i, m in enumerate(MIDDLES)],
        lines=lines,
    )


step("Last month, 280,000 rentals by tool value: 24 in 100 under €50, 8 in 100 are €250 or more.", picture())
step("A quiet week of 70,000 rentals, drawn over last month: the lines coincide. PSI is 0.0001.", picture(quiet))
step("A spring week: more mowers and trimmers, 23 in 100 are €250 or more. PSI is 0.21.", picture(spring))
step("PSI is a sum of bin terms; the €250 bin alone gives 0.041. The last bin is drawn at 425.", picture(spring, gaps=True, labels=(5,)))
