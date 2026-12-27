"""A soft margin: when no line separates the groups, C says how much a subscriber inside the street or on
the wrong side costs. Solved by changing two weights at a time until the conditions of the optimum hold;
C is chosen on 300 validation rows, and the one kept is scored on 300 test rows."""

import math
import random

from visuals import line, plot, point, side, step

GROUPS = ("cancelled", "stayed")
AXES = ("weeks away, scaled", -1.5, 3), ("stars, scaled", -2, 2)
CS = [0.01, 0.03, 0.1, 0.3, 1, 3, 10, 100]


def subscriber(rng):
    """One made-up subscriber: (weeks away, average stars), and 1 if they cancelled. The rule is assumed:
    the longer away and the lower the stars, the more cancel (about 1 in 3 here, not Potlark's 1 in 10)."""
    away, stars = rng.choices(range(9), [30, 20, 14, 10, 8, 6, 5, 4, 3])[0], round(rng.uniform(1, 5), 2)
    late, weeks = min(rng.randint(0, 3), rng.randint(0, 3)), rng.randint(1, 150)
    if away >= 5:
        p = 0.85 if stars < 3.5 else 0.45
    elif away >= 3:
        p = 0.7 if stars < 3 else 0.1
    else:
        p = 0.45 if stars < 2 else 0.04
    p += 0.15 * (late >= 2) + 0.1 * (6 < weeks <= 12)
    return (away, stars), 1 if rng.random() < p else -1


def draw(seed, n):
    rng = random.Random(seed)
    rows = [subscriber(rng) for _ in range(n)]
    return [x for x, _ in rows], [y for _, y in rows]


def fit(rows, signs, C, tolerance=1e-7):
    """The soft-margin line w·x + b = 0 for the penalty C: minimise ½‖w‖² + C × (how far each row is past its
    edge of the street), by moving two of the weights α at a time (the pair that breaks the conditions most),
    until none is broken by more than the tolerance. w is the sum of αᵢ × signᵢ × xᵢ."""
    n = len(rows)
    dot = [[sum(p * q for p, q in zip(u, v)) for v in rows] for u in rows]
    a, grad = [0.0] * n, [-1.0] * n
    for _ in range(100_000):
        up = [(-signs[t] * grad[t], t) for t in range(n) if (signs[t] > 0 and a[t] < C) or (signs[t] < 0 and a[t] > 0)]
        low = [(-signs[t] * grad[t], t) for t in range(n) if (signs[t] > 0 and a[t] > 0) or (signs[t] < 0 and a[t] < C)]
        (m, i), (m_low, j) = max(up), min(low)
        if m - m_low < tolerance:
            break
        step_ = (m - m_low) / max(dot[i][i] + dot[j][j] - 2 * dot[i][j], 1e-12)
        step_ = min(step_, C - a[i] if signs[i] > 0 else a[i], a[j] if signs[j] > 0 else C - a[j])
        a[i] += signs[i] * step_
        a[j] -= signs[j] * step_
        for t in range(n):
            grad[t] += signs[t] * (dot[t][i] - dot[t][j]) * step_
    w = tuple(sum(a[k] * signs[k] * rows[k][c] for k in range(n)) for c in range(2))
    b = (m + m_low) / 2
    for x, s, alpha in zip(rows, signs, a):  # the conditions of the optimum
        edge = s * (w[0] * x[0] + w[1] * x[1] + b)
        assert (alpha < 1e-9 and edge > 1 - 1e-3) or (alpha > C - 1e-9 and edge < 1 + 1e-3) or abs(edge - 1) < 1e-3
    assert abs(sum(al * s for al, s in zip(a, signs))) < 1e-6
    return w, b


def wrong(w, b, rows, signs):
    return sum(s * (w[0] * x[0] + w[1] * x[1] + b) <= 0 for x, s in zip(rows, signs)) / len(rows)


(x, y), (xv, yv), (xt, yt) = draw(35, 48), draw(1035, 300), draw(2035, 300)
mean = [sum(c) / 48 for c in zip(*x)]
spread = [math.sqrt(sum((v - m) ** 2 for v in c) / 48) for c, m in zip(zip(*x), mean)]


def scaled(rows):
    return [tuple((v - m) / s for v, m, s in zip(r, mean, spread)) for r in rows]


train, valid, test = scaled(x), scaled(xv), scaled(xt)
lines = {C: fit(train, y, C) for C in CS}
on_valid = {C: wrong(*lines[C], valid, yv) for C in CS}
kept = min(CS, key=lambda C: (on_valid[C], C))
assert kept == 1 and [round(on_valid[C], 3) for C in CS] == [0.343, 0.313, 0.193, 0.193, 0.18, 0.19, 0.197, 0.193]
assert round(wrong(*lines[kept], test, yt), 3) == 0.21
assert [round(2 / math.hypot(*lines[C][0]), 2) for C in CS] == [17.02, 5.67, 2.68, 1.95, 1.65, 1.54, 1.11, 1.05]
assert wrong(*lines[0.01], train, y) == 17 / 48  # a street this wide: every row is inside it, and the line says stays for all


def inside(w, b, i):
    """A subscriber on the wrong side of the line or inside the street."""
    return y[i] * (w[0] * train[i][0] + w[1] * train[i][1] + b) < 1 - 1e-6


def drawn(C):
    (w0, w1), b = lines[C]
    n = math.hypot(w0, w1)
    edge = lambda c: line(lambda t: -(w0 * t + b + c) / w1, dashed=True)
    dots = [point(px, py, GROUPS[0] if s > 0 else GROUPS[1], mark="bad" if inside((w0, w1), b, i) else None) for i, ((px, py), s) in enumerate(zip(train, y))]
    return plot(
        *AXES,
        points=dots,
        lines=[line(lambda t: -(w0 * t + b) / w1, name=f"C = {C:g}", mark="now"), edge(1), edge(-1)],
        areas=[side((w0, w1, b + 1), (-w0, -w1, -b + 1))],
        groups=GROUPS,
        equal=True,
    )


counts = {C: (sum(inside(*lines[C], i) for i in range(48)), round(wrong(*lines[C], train, y) * 48)) for C in CS}
assert [counts[C] for C in (0.1, 1, 100)] == [(29, 10), (24, 8), (21, 10)]
step("C = 0.1: a wide street, 2.68 wide. 29 of the 48 are inside it or on the wrong side (red ring), 10 on the wrong side. 19.3% of the 300 validation rows are wrong.", drawn(0.1))
step("C = 1: the street narrows to 1.65. 24 are inside or on the wrong side, 8 of them on the wrong side. 18.0% wrong on validation.", drawn(1))
step("C = 100: 1.05 wide. 21 inside or on the wrong side, 10 on the wrong side. A larger C lets fewer in, but 19.3% are wrong on validation.", drawn(100))
