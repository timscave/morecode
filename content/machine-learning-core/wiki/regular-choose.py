"""Ridge, lasso and elastic net: what each does to the five weights of the cancel model, and when to
use which."""

import math
import random

from visuals import column, records, still

rng = random.Random(7)
NAMES = ["weeks away", "stars", "late boxes", "subscribed", "recipes"]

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


def fit(strength, share, rate=2.0, rounds=1500):
    """Log loss + strength × (share × the sum of the sizes of the weights + (1 − share) × the sum of
    their squares): share 0 is ridge, 1 is lasso, and between them elastic net."""
    w, b = [0.0] * K, 0.0
    for _ in range(rounds):
        gw, gb = gradient(w, b)
        b -= rate * gb
        w = [a - rate * g for a, g in zip(w, gw)]
        w = [math.copysign(max(abs(a) - rate * strength * share, 0.0), a) for a in w]
        w = [a / (1 + 2 * rate * strength * (1 - share)) for a in w]
    return w


STRENGTH = 0.03
used = {share: sum(a != 0 for a in fit(STRENGTH, share)) for share in (0, 0.5, 1)}
assert used == {0: 5, 0.5: 3, 1: 2}

still(
    "The cancel model's five features, with λ = 0.03: ridge keeps all five, lasso two, and elastic net, half of each penalty, three.",
    column(
        records(
            ["penalty", "kept", "use it for"],
            [
                ["ridge (L2)", f"{used[0]} of 5", "many helpers"],
                ["lasso (L1)", f"{used[1]} of 5", "a short list"],
                ["elastic net", f"{used[0.5]} of 5", "look-alikes"],
            ],
            focus="use it for",
        ),
        title="λ = 0.03, on 600 subscribers",
    ),
)
