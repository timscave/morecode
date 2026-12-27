"""The first direction depends on the units: bowls counted in 12 weeks instead of a week turn it toward
the bowls axis. With each column divided by its spread, the unit no longer matters."""

import math
import random

from visuals import column, line, plot, point, still

# The 24 subscribers of pca-direction: orders a week of salads and of bowls (made up).
rng = random.Random(8)
raw = []
for _ in range(24):
    taste = rng.gauss(0, 1)
    raw.append((1.5 + 0.55 * taste + rng.gauss(0, 0.25), 1.2 + 0.4 * taste + rng.gauss(0, 0.22)))


def centered(rows):
    mean = [sum(c) / len(rows) for c in zip(*rows)]
    return [(x - mean[0], y - mean[1]) for x, y in rows]


def first_direction(rows):
    """The unit vector of the first direction: the angle of most spread, from the 2 × 2 table of variances."""
    n = len(rows)
    sxx, syy, sxy = sum(x * x for x, _ in rows) / n, sum(y * y for _, y in rows) / n, sum(x * y for x, y in rows) / n
    angle = 0.5 * math.atan2(2 * sxy, sxx - syy)
    return math.cos(angle), math.sin(angle)


def scaled(rows):
    """Each column, minus its mean, over its spread."""
    spread = [math.sqrt(sum(v * v for v in c) / len(rows)) for c in zip(*centered(rows))]
    return [(x / spread[0], y / spread[1]) for x, y in centered(rows)]


per_week = centered(raw)
per_12_weeks = centered([(x, 12 * y) for x, y in raw])
same_units = scaled(raw)
other_units = scaled([(x, 12 * y) for x, y in raw])
d_week, d_12, d_scaled = first_direction(per_week), first_direction(per_12_weeks), first_direction(same_units)
assert [round(v, 2) for v in d_week] == [0.79, 0.61] and [round(v, 2) for v in d_12] == [0.09, 1.0]
assert [round(v, 2) for v in d_scaled] == [0.71, 0.71]
var = lambda rows: [round(sum(v * v for v in c) / 24, 2) for c in zip(*rows)]
assert var(per_week) == [0.42, 0.27] and var(per_12_weeks) == [0.42, 38.6] and var(same_units) == [1.0, 1.0]
assert max(abs(a - c) + abs(b - d) for (a, b), (c, d) in zip(same_units, other_units)) < 1e-9  # the unit is gone
assert max(abs(p - q) for p, q in zip(d_scaled, first_direction(other_units))) < 1e-9


def panel(rows, direction, across, up, reach, title, note, equal):
    """The subscribers, and a line through 0 along the direction, `reach` away at each end in each column's own units."""
    dx, dy = direction
    spread = max(abs(x * dx + y * dy) for x, y in rows)
    ends = [(-spread * dx, -spread * dy), (spread * dx, spread * dy)]
    return column(plot(across, up, points=[point(x, y) for x, y in rows], lines=[line(ends, name="1st", mark="now")], equal=equal), title=title, note=note)


still(
    "The first direction of the same 24 subscribers, three ways. Bowls in a week: (0.79, 0.61). Bowls in 12 weeks: (0.09, 1.00), almost the bowls axis. Each column divided by its spread: (0.71, 0.71), in either unit.",
    panel(per_week, d_week, ("salads a week", -2, 2), ("bowls a week", -2, 2), 2, "Bowls in a week", "Spread 0.42 and 0.27.", True),
    panel(per_12_weeks, d_12, ("salads a week", -2, 2), ("bowls in 12 weeks", -24, 24), 24, "Bowls in 12 weeks", "Spread 0.42 and 38.6: the bowls dominate.", False),
    panel(same_units, d_scaled, ("salads, scaled", -2.5, 2.5), ("bowls, scaled", -2.5, 2.5), 2.5, "Both scaled", "Spread 1 and 1, whatever the unit.", True),
)
