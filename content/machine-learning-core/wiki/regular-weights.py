"""The five weights of Potlark's cancel model as the penalty grows: L2 makes every weight smaller and
none 0, L1 sets the weakest to exactly 0 one after another."""

import math
import random

from visuals import line, plot, point, step

rng = random.Random(7)
NAMES = ["weeks away", "stars", "late boxes", "subscribed", "recipes"]
GROUPS = ("L2 (ridge)", "L1 (lasso)")

# 600 subscribers, made up from an assumed rule in which the recipes in a box change nothing.
rows = []
for _ in range(600):
    away, stars = rng.randint(0, 8), rng.randint(1, 5)
    late, weeks, recipes = min(rng.randint(0, 3), rng.randint(0, 3)), rng.randint(1, 150), rng.choice([3, 5])
    z = -5.2 + 0.55 * away - 0.6 * (stars - 3) + 0.25 * late - 0.004 * (weeks - 75)
    rows.append(([away, stars, late, weeks, recipes], 1 if rng.random() < 1 / (1 + math.exp(-z)) else 0))
N, K = len(rows), len(NAMES)
means = [sum(x[j] for x, _ in rows) / N for j in range(K)]
spreads = [(sum((x[j] - means[j]) ** 2 for x, _ in rows) / N) ** 0.5 for j in range(K)]
X = [[(x[j] - means[j]) / spreads[j] for j in range(K)] for x, _ in rows]  # each feature to one scale
Y = [y for _, y in rows]
assert sum(Y) == 86


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def gradient(w, b):
    gw, gb = [0.0] * K, 0.0
    for x, y in zip(X, Y):
        error = sigmoid(sum(a * c for a, c in zip(w, x)) + b) - y
        gw = [g + error * c / N for g, c in zip(gw, x)]
        gb += error / N
    return gw, gb


def fit(strength, kind, rate=2.0, rounds=1500):
    """Log loss + strength × the sum of the squared weights (L2) or of their sizes (L1), by gradient
    descent; for L1, each step then moves a weight `rate × strength` towards 0 and stops it there."""
    w, b = [0.0] * K, 0.0
    for _ in range(rounds):
        gw, gb = gradient(w, b)
        b -= rate * gb
        if kind == "L2":
            w = [a - rate * (g + 2 * strength * a) for a, g in zip(w, gw)]
        else:
            w = [a - rate * g for a, g in zip(w, gw)]
            w = [math.copysign(max(abs(a) - rate * strength, 0.0), a) for a in w]
    return w


STRENGTHS = [0, 0.01, 0.02, 0.03]
l2 = {s: fit(s, "L2") for s in STRENGTHS}
l1 = {s: fit(s, "L1") for s in STRENGTHS}
assert [round(a, 2) for a in l2[0]] == [1.36, -0.84, 0.28, -0.19, -0.03]
zeros = [sum(a == 0 for a in l1[s]) for s in STRENGTHS]
assert zeros == [0, 1, 2, 3] and l1[0.01][4] == 0 and l1[0.02][3] == 0 and l1[0.03][2] == 0
assert all(a != 0 for s in STRENGTHS for a in l2[s])  # L2 sets none to 0
for before, after in zip(STRENGTHS, STRENGTHS[1:]):  # here every L2 weight gets smaller
    assert all(abs(a) < abs(c) for a, c in zip(l2[after], l2[before]))
assert round(l2[0.02][4], 2) == -0.02
assert [round(a, 2) for a in l2[0.03]] == [0.71, -0.46, 0.16, -0.08, -0.01]
assert [round(a, 2) for a in l1[0.03]][:2] == [0.85, -0.45]


def picture(strength):
    top = K  # the first feature on the top row
    points = [point(w, top - j + 0.28, GROUPS[0], label=NAMES[j]) for j, w in enumerate(l2[strength])]
    points += [point(w, top - j - 0.28, GROUPS[1], mark="now" if w == 0 and strength else None) for j, w in enumerate(l1[strength])]
    return plot(("weight", -1.5, 1.5), ("feature", 0, K + 1), groups=GROUPS, points=points, lines=[line([(0, 0), (0, K + 1)], dashed=True)])


step(
    "The cancel model's five weights, each feature on one scale. With λ = 0 both penalties give the same weights.",
    picture(0),
)
step("λ = 0.01: L2 makes all five smaller. L1 sets **recipes** to exactly 0, and it does nothing in this data.", picture(0.01))
step("λ = 0.02: L1 sets **subscribed** to 0 as well. L2's smallest weight, recipes, is −0.02 and not 0.", picture(0.02))
step("λ = 0.03: L1 keeps weeks away, stars and nothing else. L2 still uses all five features.", picture(0.03))
