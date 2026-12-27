"""The direction along which 24 subscribers spread most: each point is projected on a line through their
mean, and the line is turned. The spread along a line is the mean of the squared distances of the projections
from the center. The best angle is found by trying 3,600, and checked against the closed form."""

import math
import random

from visuals import line, plot, point, step

GROUPS = ("subscribers", "projected")
AXES = ("salads a week", -2, 2), ("bowls a week", -2, 2)

# 24 made-up subscribers: orders a week of two kinds of dish, linked by a taste for veggie food (assumed).
rng = random.Random(8)
raw = []
for _ in range(24):
    taste = rng.gauss(0, 1)
    raw.append((1.5 + 0.55 * taste + rng.gauss(0, 0.25), 1.2 + 0.4 * taste + rng.gauss(0, 0.22)))
mean = [sum(c) / 24 for c in zip(*raw)]
rows = [(round(x - mean[0], 3), round(y - mean[1], 3)) for x, y in raw]  # both columns are orders a week: no scaling


def spread(degrees):
    """The mean of the squared distances from the center, of the rows projected on the line at this angle."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return sum((x * c + y * s) ** 2 for x, y in rows) / 24


# The best angle of 3,600 tried (a tenth of a degree apart), and the closed form from the 2 × 2 table of variances.
best = max(range(1800), key=lambda t: spread(t / 10)) / 10
sxx = sum(x * x for x, _ in rows) / 24
syy = sum(y * y for _, y in rows) / 24
sxy = sum(x * y for x, y in rows) / 24
first = 0.5 * (sxx + syy) + math.hypot((sxx - syy) / 2, sxy)
second = 0.5 * (sxx + syy) - math.hypot((sxx - syy) / 2, sxy)
angle = math.degrees(0.5 * math.atan2(2 * sxy, sxx - syy))
assert abs(angle - best) < 0.1 and abs(spread(best) - first) < 1e-4
assert abs(spread(angle + 90) - second) < 1e-9 and abs(first + second - (sxx + syy)) < 1e-9  # the two spreads add up to the total
assert abs(spread(angle) - spread(angle + 180)) < 1e-12  # the arrow the other way: the same spread, the same line


def drawn(degrees, arrow=False):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    along = [x * c + y * s for x, y in rows]
    dots = [point(x, y, GROUPS[0]) for x, y in rows] + [point(a * c, a * s, GROUPS[1]) for a in along]
    pairs = [line([(x, y), (a * c, a * s)], dashed=True) for (x, y), a in zip(rows, along)]
    axis = line([(-2.2 * c, -2.2 * s), (2.2 * c, 2.2 * s)], arrow=arrow, mark="now")
    return plot(*AXES, points=dots, lines=[axis, *pairs], groups=GROUPS, equal=True)


def nothing():
    return plot(*AXES, points=[point(x, y, GROUPS[0]) for x, y in rows] + [point(0, 0, GROUPS[1])] * 0, groups=GROUPS, equal=True)


assert [round(v, 2) for v in (spread(0), spread(90), first, second)] == [0.42, 0.27, 0.64, 0.05] and round(angle, 1) == 37.5
assert round(first + second, 2) == round(sxx + syy, 2) == 0.69
step("24 subscribers: orders a week of salads and of bowls, each minus its mean, so the middle is 0. Both are orders a week, so no scaling is needed.", nothing())
step(f"A line along the salads axis (0°), each subscriber projected on it (squares). The spread of the projections, their mean squared distance from 0, is {spread(0):.2f}.", drawn(0))
step(f"Turned to 90°, along the bowls axis: the spread is {spread(90):.2f}.", drawn(90))
step(f"At {angle:.1f}° the spread is the most of any angle, {first:.2f}: the first direction. Its arrow can point either way.", drawn(angle, arrow=True))
step(f"At a right angle to it, the spread is {second:.2f}. The two add up to {first + second:.2f}, the salads' spread {sxx:.2f} plus the bowls' {syy:.2f}.", drawn(angle + 90, arrow=True))
