"""A weight of a logistic regression multiplies the odds: each week more since the last box doubles
them, while the chance itself grows by different amounts."""

import math

from visuals import column, records, still

AWAY = [0, 1, 2, 3, 4, 6, 3, 5, 6, 8]  # weeks since the subscriber's last box, x
CANCELLED = [0, 0, 0, 0, 0, 0, 1, 1, 1, 1]  # 1 if they cancelled within four weeks, y


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def logistic(xs, ys, rate=0.5, rounds=20_000):
    w = b = 0.0
    for _ in range(rounds):
        gw = gb = 0.0
        for x, y in zip(xs, ys):
            error = sigmoid(w * x + b) - y
            gw, gb = gw + error * x, gb + error
        w, b = w - rate * gw / len(xs), b - rate * gb / len(xs)
    return w, b


w, b = logistic(AWAY, CANCELLED)
assert (round(w, 3), round(b, 3)) == (0.706, -3.298) and round(math.exp(w), 2) == 2.03  # e to the weight: the odds are multiplied by this each week
WEEKS = [3, 4, 5, 6, 7]
rows = []
for x in WEEKS:
    z = w * x + b
    chance = sigmoid(z)
    odds = chance / (1 - chance)
    assert abs(odds - math.exp(z)) < 1e-9  # the odds are e to the score
    rows.append([str(x), f"{z:.2f}".replace("-", "−"), f"{odds:.2f}", f"{chance:.3f}"])
assert [r[2] for r in rows] == ["0.31", "0.62", "1.26", "2.56", "5.18"]
assert [r[3] for r in rows] == ["0.235", "0.384", "0.558", "0.719", "0.838"]
steps = [round(float(c) - float(a), 2) for a, c in zip([r[3] for r in rows], [r[3] for r in rows[1:]])]
assert (min(steps), max(steps)) == (0.12, 0.17)  # the chance does not grow by one amount

still(
    "Each week multiplies the odds by e^0.706 = 2.03, while the chance grows by 0.12 to 0.17.",
    column(
        records(["weeks", "score z", "odds", "chance ŷ"], rows, focus="odds", now=2),
        title="ŷ = σ(0.706x − 3.298)",
        note="odds = ŷ / (1 − ŷ)",
    ),
)
