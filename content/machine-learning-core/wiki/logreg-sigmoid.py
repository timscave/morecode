"""Ten Potlark subscribers: a straight line through their yes and no gives numbers that are no
chance, and the sigmoid bends a line's score into one between 0 and 1."""

import math

from visuals import line, plot, point, step

AWAY = [0, 1, 2, 3, 4, 6, 3, 5, 6, 8]  # weeks since the subscriber's last box, x
CANCELLED = [0, 0, 0, 0, 0, 0, 1, 1, 1, 1]  # 1 if they cancelled within four weeks, y
GROUPS = ("cancelled", "stayed")
AXES = ("weeks since last box", 0, 12), ("ŷ, chance to cancel", -0.2, 1.6)


def least_squares(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    w = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return w, my - w * mx


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def logistic(xs, ys, rate=0.5, rounds=20_000):
    """Logistic regression by gradient descent on the log loss."""
    w = b = 0.0
    for _ in range(rounds):
        gw = gb = 0.0
        for x, y in zip(xs, ys):
            error = sigmoid(w * x + b) - y
            gw, gb = gw + error * x, gb + error
        w, b = w - rate * gw / len(xs), b - rate * gb / len(xs)
    return w, b


lw, lb = least_squares(AWAY, CANCELLED)
assert (round(lw, 2), round(lb, 2)) == (0.12, -0.06)
assert round(lw * 12 + lb, 2) == 1.40 and lb < 0  # above 1 at 12 weeks, below 0 at 0 weeks

w, b = logistic(AWAY, CANCELLED)
assert (round(w, 2), round(b, 1)) == (0.71, -3.3)
assert round(sigmoid(w * 6 + b), 2) == 0.72
middle = -b / w  # where the score is 0 and the chance 50%
assert round(middle, 1) == 4.7 and abs(sigmoid(w * middle + b) - 0.5) < 1e-12
assert all(0 < sigmoid(w * x / 10 + b) < 1 for x in range(121))


def picture(lines=(), ringed=None):
    points = [
        point(x, y, GROUPS[0] if y else GROUPS[1], label=label, mark="now" if label else None)
        for i, (x, y) in enumerate(zip(AWAY, CANCELLED))
        for label in [ringed[1] if ringed and ringed[0] == i else None]
    ]
    return plot(*AXES, groups=GROUPS, points=points, lines=list(lines))


straight = line(lambda x: lw * x + lb, name="1.40", mark="now")
curve = line(lambda x: sigmoid(w * x + b), name="ŷ", mark="now")
step(
    "Ten Potlark subscribers: the circles cancelled within four weeks (y = 1), the squares stayed (y = 0).",
    picture(),
)
step(
    "A least-squares line through them says **1.40** at 12 weeks, and −0.06 at 0: neither is a chance.",
    picture([straight]),
)
step(
    "Logistic regression keeps a line's score, 0.71x − 3.3, and the **sigmoid** bends it into 0 to 1.",
    picture([curve]),
)
step(
    "The ringed subscriber stayed after 6 weeks away, yet the model gives ŷ = **0.72**, a 72% chance to cancel.",
    picture([curve], ringed=(5, "0.72")),
)
step(
    "At 4.7 weeks the score is 0 and ŷ is **0.5**. From there on, the model's answer is \"cancels\".",
    picture([curve, line([(middle, -0.2), (middle, 0.5)], dashed=True)]),
)
