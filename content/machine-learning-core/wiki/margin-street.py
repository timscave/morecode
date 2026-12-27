"""Of the lines that separate 14 subscribers, the widest street: found by trying every line that two or
three of the points fix, and checked by turning a line through 3,600 directions. Only the points on the
edges of the street, the support vectors, set the line."""

import itertools
import math
import random

from visuals import line, plot, point, side, step

GROUPS = ("cancelled", "stayed")
AXES = ("weeks away, scaled", -2.5, 2.5), ("stars, scaled", -2, 2)

# 14 subscribers picked for the lesson, so that a line can separate them: 7 cancelled, 7 stayed.
rng = random.Random(70)
raw, cancelled = [], []
for _ in range(7):
    raw.append((rng.randint(4, 8), round(rng.uniform(1.0, 3.4), 1)))
    raw.append((rng.randint(0, 4), round(rng.uniform(2.6, 4.9), 1)))
    cancelled += [True, False]
assert len(set(raw)) == 14
mean = [sum(c) / 14 for c in zip(*raw)]
spread = [math.sqrt(sum((v - m) ** 2 for v in c) / 14) for c, m in zip(zip(*raw), mean)]
spots = [tuple((v - m) / s for v, m, s in zip(x, mean, spread)) for x in raw]
sign = [1 if c else -1 for c in cancelled]  # +1 cancelled, -1 stayed


def score(w, b, x):
    return w[0] * x[0] + w[1] * x[1] + b


def street(w, b, rows, signs):
    """The width of the street of the line w·x + b = 0: twice the distance to the nearest row, or 0 if
    it does not separate the two groups (every row on its own side)."""
    gaps = [s * score(w, b, x) / math.hypot(*w) for x, s in zip(rows, signs)]
    return 2 * min(gaps) if min(gaps) > 0 else 0


def widest(rows, signs):
    """Each candidate line is fixed by two rows of the two groups (their perpendicular bisector) or by
    two rows of one group and one of the other (parallel to the first two, halfway to the third)."""
    found = []
    pairs = [(i, j) for i in range(len(rows)) for j in range(len(rows)) if signs[i] > 0 > signs[j]]
    for i, j in pairs:
        w = (rows[i][0] - rows[j][0], rows[i][1] - rows[j][1])
        found.append((w, -(score(w, 0, rows[i]) + score(w, 0, rows[j])) / 2))
    for same in (1, -1):
        mine = [k for k in range(len(rows)) if signs[k] == same]
        for i, j in itertools.combinations(mine, 2):
            w = (rows[i][1] - rows[j][1], rows[j][0] - rows[i][0])
            for k in (k for k in range(len(rows)) if signs[k] == -same):
                found.append((w, -(score(w, 0, rows[i]) + score(w, 0, rows[k])) / 2))
    found += [((-w[0], -w[1]), -b) for w, b in found]  # a line is also its other way round
    best = max(((street(w, b, rows, signs), w, b) for w, b in found), key=lambda t: t[0])
    return best[0], best[1], best[2]


def at_angle(rows, signs, degrees):
    """The line in the middle of the gap between the groups when the rows are seen along one direction:
    the street it has, and the line."""
    w = (math.cos(math.radians(degrees)), math.sin(math.radians(degrees)))
    ahead = [score(w, 0, x) for x, s in zip(rows, signs) if s > 0]
    behind = [score(w, 0, x) for x, s in zip(rows, signs) if s < 0]
    gap = min(ahead) - max(behind)
    return (gap, w, -(min(ahead) + max(behind)) / 2) if gap > 0 else (0, w, 0)


width, w, b = widest(spots, sign)
by_angle = max((at_angle(spots, sign, d / 10) for d in range(3600)), key=lambda t: t[0])
assert abs(width - by_angle[0]) < 0.001  # two ways to the same street
holders = [i for i, (x, s) in enumerate(zip(spots, sign)) if abs(s * score(w, b, x) / math.hypot(*w) - width / 2) < 1e-9]
assert round(width, 2) == 1.27 and len(holders) == 3 and sum(sign[i] for i in holders) in (-1, 1)
assert all(s * score(w, b, x) / math.hypot(*w) > width / 2 - 1e-9 for x, s in zip(spots, sign))  # no point inside the street

# Three other lines that separate them, each in the middle of its own gap.
others = [at_angle(spots, sign, d) for d in (-60, -20, 5)]
assert [round(g, 2) for g, *_ in others] == [0.87, 0.96, 0.25] and all(g < width for g, *_ in others)

# Only the 3 support vectors: the same line. Move one of the others closer, but outside the street: the same line.
only = widest([spots[i] for i in holders], [sign[i] for i in holders])
assert abs(only[0] - width) < 1e-9 and max(abs(a - c) for a, c in zip(only[1], w)) < 1e-9 and abs(only[2] - b) < 1e-9
unit = (w[0] / math.hypot(*w), w[1] / math.hypot(*w))
far = 7  # a stayed subscriber far from the street, 1.91 from the line
assert far not in holders and round(sign[far] * score(unit, b / math.hypot(*w), spots[far]), 2) == 1.91
closer = list(spots)
closer[far] = (spots[far][0] - 0.907 * unit[0] * sign[far], spots[far][1] - 0.907 * unit[1] * sign[far])
assert round(sign[far] * score(unit, b / math.hypot(*w), closer[far]), 3) == 1.0 > width / 2  # outside the street, which is 0.64 each side
same = widest(closer, sign)
assert abs(same[0] - width) < 1e-9 and abs(same[2] - b) < 1e-9
# Move a support vector 0.45 toward the street: the line turns and the street narrows.
moved = list(spots)
moved[2] = (spots[2][0] - 0.45, spots[2][1])
turned = widest(moved, sign)
assert round(turned[0], 2) == 1.0 and abs(turned[1][0] / turned[1][1] - w[0] / w[1]) > 0.1


def draw(rows, result, held=()):
    """The points, the line of `result` = (width, w, b), and the edges of its street."""
    street_width, (w0, w1), c = result
    n = math.hypot(w0, w1)
    w0, w1, c = w0 / n, w1 / n, c / n

    def at(offset):
        return line(lambda x: -(w0 * x + c + offset) / w1, dashed=True)

    dots = [point(x, y, GROUPS[0] if s > 0 else GROUPS[1], mark="now" if i in held else None) for i, ((x, y), s) in enumerate(zip(rows, sign))]
    band = side((w0, w1, c + street_width / 2), (-w0, -w1, -c + street_width / 2))
    return plot(*AXES, points=dots, lines=[line(lambda x: -(w0 * x + c) / w1, name=f"{street_width:.2f}", mark="now"), at(street_width / 2), at(-street_width / 2)], areas=[band], groups=GROUPS, equal=True)


def across(g, w, c):
    """A dashed line named by its street, drawn so that its name ends up at the top or the right edge."""
    if abs(w[1]) < abs(w[0]):  # steep: go from the bottom to the top of the axes
        return line([(-(w[1] * y + c) / w[0], y) for y in (-2, 2)], name=f"{g:.2f}", dashed=True)
    return line(lambda x: -(w[0] * x + c) / w[1], name=f"{g:.2f}", dashed=True)


dots = [point(x, y, GROUPS[0] if s > 0 else GROUPS[1]) for (x, y), s in zip(spots, sign)]
step("14 subscribers picked for the lesson, scaled: 7 cancelled (circles), 7 stayed (squares). A line can separate them, and many do.", plot(*AXES, points=dots, groups=GROUPS, equal=True))
step(
    "Three lines that separate them, each in the middle of its gap. Seen from its own side, each has a street, the gap between the groups: 0.87, 0.96 and 0.25 wide.",
    plot(*AXES, points=dots, lines=[across(g, w0, c) for g, w0, c in others], groups=GROUPS, equal=True),
)
step(
    f"The widest street, {width:.2f}, found by trying every line that 2 or 3 of the points fix, and by turning a line through 3,600 directions. No subscriber is inside it; 3 ringed ones are on its edges.",
    draw(spots, (width, w, b), holders),
)
step(
    "The 3 on the edges, alone, give the same line. A stayed subscriber moves 0.91 toward the street, still outside it: the line and the street do not change.",
    draw(closer, same, holders),
)
step(
    "A ringed subscriber moves 0.45 toward the street: the line turns and the street narrows to 1.00. The support vectors alone set the line.",
    draw(moved, turned, holders),
)
