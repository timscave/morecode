"""A/A tests, where both groups get the same ranking, looked at after every 10,000 renters a group:
stopping at the first look that seems to win finds gaps that aren't there."""

import math
import random

from visuals import line, plot, step

P = 0.10  # both groups book at 10%: there is no real gap
LOOK, LOOKS = 10_000, 25  # a look after every 10,000 renters a group, to 250,000


def edge(n):
    """Half the width of the 95% interval of the gap at n renters a group, in points."""
    return 100 * 1.96 * math.sqrt(2 * P * (1 - P) / n)


def test(rng):
    """One A/A test: its gap in points, B − A, at each look."""
    a = b = 0
    gaps = []
    for i in range(1, LOOKS + 1):
        a += rng.binomialvariate(LOOK, P)
        b += rng.binomialvariate(LOOK, P)
        gaps.append(100 * (b - a) / (i * LOOK))
    return gaps


def first_out(gaps):
    """The first look whose interval no longer holds 0, or None."""
    return next((i for i, g in enumerate(gaps) if abs(g) > edge((i + 1) * LOOK)), None)


# The rule, from many tests: 5% at the end, as designed, and about a quarter with 25 looks.
rng = random.Random(672)
many = [test(rng) for _ in range(10_000)]
at_end = sum(abs(g[-1]) > edge(LOOKS * LOOK) for g in many) / len(many)
ever = sum(first_out(g) is not None for g in many) / len(many)
assert 0.045 < at_end < 0.056 and 0.24 < ever < 0.30
END, EVER = round(100 * at_end), round(100 * ever)

rng = random.Random(674)
drawn = [test(rng) for _ in range(20)]
stopped = [first_out(g) for g in drawn]
wrong = sum(s is not None for s in stopped)
wrong_at_end = sum(abs(g[-1]) > edge(LOOKS * LOOK) for g in drawn)
assert (wrong, wrong_at_end) == (5, 1)
XS = [(i + 1) * LOOK / 1_000 for i in range(LOOKS)]


def picture(count, stop=False, end=False):
    lines = [
        line([(0, 0), (260, 0)], dashed=True),
        line([(x, edge(x * 1_000)) for x in XS], mark="now"),
        line([(x, -edge(x * 1_000)) for x in XS], mark="now"),
    ]
    for g, s in zip(drawn[:count], stopped[:count]):
        last = s if stop and s is not None else LOOKS - 1
        out = (stop and s is not None) or (end and abs(g[-1]) > edge(LOOKS * LOOK))
        points = [(x, max(min(y, 1.5), -1.5)) for x, y in zip(XS[: last + 1], g[: last + 1])]
        if len(points) == 1:
            points.append(points[0])
        lines.append(line(points, mark="bad" if out else None))
    return plot(("renters a group (k)", 0, 260), ("B − A (points)", -1.5, 1.5), lines=lines)


step(
    "An **A/A test**: both groups get the old ranking, so the true gap is 0. Its gap wanders.",
    picture(1),
)
step(
    "20 such tests, looked at every 10,000 renters a group. Outside the two smooth curves, a range misses 0.",
    picture(20),
)
step(
    f"Stop at the first look outside, and **{wrong} of 20** find a winner or a loser that isn't there.",
    picture(20, stop=True),
)
step(
    f"Looked at once, at the planned end: **{wrong_at_end} of 20** outside, the 1 in 20 the test was made for.",
    picture(20, end=True),
)
step(
    f"In 10,000 such tests: {END}% wrong at the end, but **{EVER}%** for those that may stop at any of 25 looks.",
    picture(20, stop=True),
)
