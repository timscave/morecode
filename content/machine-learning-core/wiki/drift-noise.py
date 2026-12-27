"""How far PSI moves between two weeks with nothing changed, and so where an alert's level comes from.
For each size of week, 4,000 pairs of a week and a last month (four times as many rentals) are drawn from
the same tool values, bin by bin, and PSI is worked out for each pair."""

import math
import random

from visuals import column, line, plot, records, still

EDGES = [0, 50, 100, 150, 200, 250, 300, 350, 400, math.inf]


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def share(garden):
    """As in drift-histogram: a tool's value is lognormal, median 70 euros, 300 for the garden tools."""

    def below(v):
        if math.isinf(v):
            return 1.0
        return (1 - garden) * phi((math.log(v) - math.log(70)) / 0.55) + garden * phi((math.log(v) - math.log(300)) / 0.3) if v > 0 else 0.0

    return [below(hi) - below(lo) for lo, hi in zip(EDGES, EDGES[1:])]


def counts(rng, n, shares):
    left, rest, out = n, 1.0, []
    for p in shares[:-1]:
        c = rng.binomialvariate(left, p / rest)
        out.append(c)
        left, rest = left - c, rest - p
    return out + [left]


def psi(last, now):
    """A bin with no rentals counts as half a rental, so that a small week can be worked out."""
    n, m = sum(last) + 4.5, sum(now) + 4.5
    return sum(((b + 0.5) / m - (a + 0.5) / n) * math.log(((b + 0.5) / m) / ((a + 0.5) / n)) for a, b in zip(last, now))


SIZES = [100, 1000, 10_000, 70_000]  # rentals in a week: a small city, a big one, a day's worth, all of Borrowbench
rng = random.Random(11)


def spread(n, garden, pairs):
    """PSI of `pairs` weeks of n rentals, each against its own last month of 4n rentals."""
    month = share(0.10)
    return sorted(psi(counts(rng, 4 * n, month), counts(rng, n, share(garden))) for _ in range(pairs))


quiet = [spread(n, 0.10, 4000) for n in SIZES]
typical = [s[len(s) // 2] for s in quiet]
limit = [s[-4] for s in quiet]  # 999 of 1,000 weeks with nothing changed stay under it
small = [spread(n, 0.12, 400)[200] for n in SIZES]  # garden tools 12 requests in 100, not 10
spring = [spread(n, 0.30, 400)[200] for n in SIZES]  # 30 in 100

# Usual: the limit is close to 33 over the rentals of the week (1.25 × 26.1, the 99.9th point of a chi-squared with 8 degrees).
above = lambda q, v: sum(x > v for x in quiet[q]) / len(quiet[q])  # noqa: E731
assert round(100 * above(0, 0.1)) == 38 and round(1000 * above(0, 0.25)) == 6 and all(above(i, 0.1) == 0 for i in (1, 2, 3))  # a quiet week passes 0.1 in 38 of 100 at 100 rentals, and never at 1,000
assert all(abs(l * n / 32.7 - 1) < 0.2 for l, n in zip(limit[1:], SIZES[1:]))
assert limit[0] > 0.1 and limit[1] < 0.1 and limit[3] < 0.001  # 0.1 is too high for a week of 1,000 and far too high for 70,000
assert round(small[3] / limit[3]) == 7 and round(0.1 / small[3]) == 31  # 7 times its level, 30 times under 0.1
assert spring[0] < limit[0] and small[1] < limit[1] and small[3] > limit[3]  # the small shift shows at 70,000 and not at 1,000


def log10(x):
    return math.log10(x)


def pts(values):
    return [(log10(n), log10(v)) for n, v in zip(SIZES, values)]


still(
    "Nothing changed, 4,000 weeks: the PSI that 999 in 1,000 stay under, and the middle one.",
    column(
        plot(
            ("log₁₀ rentals a week", 2, 5),
            ("log₁₀ PSI", -4.5, 0),
            lines=[
                line([(2, -1), (5, -1)], dashed=True),
                line([(2, log10(0.25)), (5, log10(0.25))], dashed=True),
                line(pts(typical), name="middle"),
                line(pts(limit), name="limit", mark="now"),
                line(pts(small), name="12 in 100"),
                line(pts(spring), name="spring"),
            ],
        ),
        title="PSI with nothing changed",
        note="dashed: 0.1, 0.25; a shifted week: 12 and 30 in 100 garden tools",
    ),
    column(
        records(
            ["rentals", "middle", "limit"],
            [[f"{n:,}", f"{t:.4f}", f"{l:.4f}"] for n, t, l in zip(SIZES, typical, limit)],
            focus="limit",
        ),
        title="A week with no change",
    ),
)
