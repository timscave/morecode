"""Two rings of subscribers that no line separates. A third column, z = weeks² + stars², lets a flat cut do it, and
that cut is a circle in the two columns. A kernel gets the same kind of boundary without writing z out."""

import math
import random

from visuals import column, line, plot, point, still

GROUPS = ("cancelled", "stayed")
SIDE = ("weeks away, scaled", -3, 3), ("stars, scaled", -3, 3)


def rows(seed, n):
    """n subscribers, half in a ring around the usual (both columns near their mean), who stay, and half in
    a wider ring around it, who cancel. Made up for the lesson: the rings are an assumption."""
    rng = random.Random(seed)
    found = []
    for i in range(n):
        stays = i % 2 == 0
        radius = abs(rng.gauss(0.75, 0.3)) if stays else rng.gauss(1.95, 0.35)
        angle = rng.uniform(0, 2 * math.pi)
        found.append(((round(radius * math.cos(angle), 2), round(radius * math.sin(angle), 2)), -1 if stays else 1))
    return [x for x, _ in found], [s for _, s in found]


def fit(table, signs, C, tolerance=1e-7):
    """A soft-margin classifier from a table of products (the kernel) between rows, by changing two of the
    weights α at a time until the conditions of the optimum hold. The answer for a row is
    Σ αₖ × signₖ × product(rowₖ, row) + b."""
    n = len(signs)
    a, grad = [0.0] * n, [-1.0] * n
    for _ in range(100_000):
        up = [(-signs[t] * grad[t], t) for t in range(n) if (signs[t] > 0 and a[t] < C) or (signs[t] < 0 and a[t] > 0)]
        low = [(-signs[t] * grad[t], t) for t in range(n) if (signs[t] > 0 and a[t] > 0) or (signs[t] < 0 and a[t] < C)]
        (m, i), (m_low, j) = max(up), min(low)
        if m - m_low < tolerance:
            break
        move = (m - m_low) / max(table[i][i] + table[j][j] - 2 * table[i][j], 1e-12)
        move = min(move, C - a[i] if signs[i] > 0 else a[i], a[j] if signs[j] > 0 else C - a[j])
        a[i] += signs[i] * move
        a[j] -= signs[j] * move
        for t in range(n):
            grad[t] += signs[t] * (table[t][i] - table[t][j]) * move
    b = (m + m_low) / 2
    for k in range(n):  # the conditions of the optimum
        edge = signs[k] * (sum(a[t] * signs[t] * table[t][k] for t in range(n)) + b)
        assert (a[k] < 1e-9 and edge > 1 - 1e-3) or (a[k] > C - 1e-9 and edge < 1 + 1e-3) or abs(edge - 1) < 1e-3
    return [al * s for al, s in zip(a, signs)], b


def dot(u, v):
    return sum(p * q for p, q in zip(u, v))


def lifted(x):
    """The two columns and a third, z = x² + y²."""
    return (x[0], x[1], x[0] ** 2 + x[1] ** 2)


train, y = rows(14, 24)
test, yt = rows(15, 200)
assert sorted(set(y)) == [-1, 1] and sum(s > 0 for s in y) == 12

# 1. The best line the soft margin finds, C = 1.
lines = [[dot(u, v) for v in train] for u in train]
coef, b = fit(lines, y, 1)
w = [sum(c * x[k] for c, x in zip(coef, train)) for k in range(2)]
flat = lambda x: dot(w, x) + b
wrong = lambda f, xs, ys: sum(s * f(x) <= 0 for x, s in zip(xs, ys))
assert (wrong(flat, train, y), wrong(flat, test, yt)) == (6, 67)  # the line is wrong on 6 of 24 and on 67 of 200 others

# 2. A third column z = x² + y² and a plane through the three columns.
tops = [lifted(x) for x in train]
inner = max(z for (_, _, z), s in zip(tops, y) if s < 0)
outer = min(z for (_, _, z), s in zip(tops, y) if s > 0)
assert round(inner, 1) == 1.2 and round(outer, 1) == 2.3  # every stayed subscriber is under 1.2, every cancelled over 2.3
three = fit([[dot(u, v) for v in tops] for u in tops], y, 1)
coef3, b3 = three
w3 = [sum(c * t[k] for c, t in zip(coef3, tops)) for k in range(3)]
plane = lambda x: dot(w3, lifted(x)) + b3
assert (wrong(plane, train, y), wrong(plane, test, yt)) == (0, 12)
# w·(x, y, x² + y²) + b = 0 is a circle: its center and radius.
center = (-w3[0] / (2 * w3[2]), -w3[1] / (2 * w3[2]))
radius = math.sqrt(center[0] ** 2 + center[1] ** 2 - b3 / w3[2])
assert round(radius, 1) == 1.4 and max(abs(c) for c in center) < 0.1

# 3. A kernel: the product the extra columns would give, without writing them. The radial kernel
# exp(−γ × squared distance), with γ = 1 ÷ (columns × the variance of all the numbers), as scikit-learn's default.
numbers = [v for x in train for v in x]
gamma = 1 / (2 * (sum(v * v for v in numbers) / 48 - (sum(numbers) / 48) ** 2))  # 1 ÷ (2 columns × their variance)
radial = lambda u, v: math.exp(-gamma * ((u[0] - v[0]) ** 2 + (u[1] - v[1]) ** 2))
coef_k, b_k = fit([[radial(u, v) for v in train] for u in train], y, 1)
kernel = lambda x: sum(c * radial(t, x) for c, t in zip(coef_k, train)) + b_k
supports = sum(abs(c) > 1e-9 for c in coef_k)
assert (wrong(kernel, train, y), wrong(kernel, test, yt)) == (0, 14) and round(gamma, 2) == 0.40 and supports == 18


def ring(f, level=0, size=70):
    """Where f is 0 around the middle: the point on each of 90 rays where f changes sign."""
    spots = []
    for k in range(91):
        angle = 2 * math.pi * k / 90
        lo, hi = 0.0, 2.9
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f((mid * math.cos(angle), mid * math.sin(angle))) * f((0, 0)) > 0 else (lo, mid)
        spots.append((lo * math.cos(angle), lo * math.sin(angle)))
    return spots


def sheet(extra=()):
    return plot(*SIDE, points=[point(x, y2, GROUPS[0] if s > 0 else GROUPS[1]) for (x, y2), s in zip(train, y)], lines=list(extra), groups=GROUPS, equal=True)


wide = [line(lambda t: -(w[0] * t + b) / w[1], name="line")]
still(
    f"Left: no line separates the rings: the best (C = 1) is wrong on 6 of 24. Middle: with z, all stayed are under {inner:.1f}, all cancelled over {outer:.1f}. Right: the cut is a circle.",
    column(sheet(wide), title="Two columns", note="The best line is wrong on 6 of the 24, and 67 of 200 new subscribers."),
    column(
        plot(
            ("weeks away, scaled", -3, 3),
            ("z = weeks² + stars²", 0, 7),
            points=[point(x, z, GROUPS[0] if s > 0 else GROUPS[1]) for (x, _, z), s in zip(tops, y)],
            lines=[line([(-3, inner), (3, inner)], dashed=True), line([(-3, outer), (3, outer)], dashed=True)],
            groups=GROUPS,
        ),
        title="A third column, z",
        note="Any flat cut between the dashed lines separates all 24: z = weeks² + stars².",
    ),
    column(
        sheet([line(ring(plane), name="3 columns"), line(ring(kernel), dashed=True)]),
        title="Back in two columns",
        note="Wrong on 12 of 200 new subscribers with the third column (solid), 14 with the kernel (dashed).",
    ),
)
