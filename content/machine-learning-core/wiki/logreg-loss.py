"""Log loss: what each of the ten subscribers costs the model of the opening picture. Sure and right
costs little, sure and wrong costs a lot."""

import math

from visuals import line, plot, point, step

AWAY = [0, 1, 2, 3, 4, 6, 3, 5, 6, 8]  # weeks since the subscriber's last box, x
CANCELLED = [0, 0, 0, 0, 0, 0, 1, 1, 1, 1]  # 1 if they cancelled within four weeks, y
GROUPS = ("cancelled", "stayed")
AXES = ("ŷ, chance to cancel", 0, 1), ("loss", 0, 5)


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


def loss(chance, y):
    """The log loss of one subscriber: −log of the chance the model gave to what happened."""
    return -math.log(chance) if y else -math.log(1 - chance)


w, b = logistic(AWAY, CANCELLED)
chances = [sigmoid(w * x + b) for x in AWAY]
losses = [loss(p, y) for p, y in zip(chances, CANCELLED)]
mean = sum(losses) / len(losses)
assert [round(chances[i], 2) for i in (9, 6, 5)] == [0.91, 0.24, 0.72]
assert [round(losses[i], 2) for i in (9, 6, 5)] == [0.09, 1.45, 1.27]
assert round(loss(0.99, 0), 2) == 4.61 and round(loss(0.5, 1), 2) == round(loss(0.5, 0), 2) == 0.69
assert round(mean, 2) == 0.47

CURVES = [
    # Drawn from 1 down to 0, so that its name is at the top, clear of the points near 1.
    line([(p / 1000, loss(p / 1000, 1)) for p in range(1000, 0, -1)], name="if cancelled"),
    line(lambda p: loss(min(p, 1 - 1e-9), 0), name="if stayed"),
]


def one(chance, y, label):
    return plot(*AXES, groups=GROUPS, points=[point(chance, loss(chance, y), GROUPS[0] if y else GROUPS[1], label=label, mark="now")], lines=CURVES)


step(
    "The loss of one subscriber is −log of the chance the model gave to what happened. It has two curves.",
    plot(*AXES, groups=GROUPS, lines=CURVES),
)
step("Cancelled after 8 weeks away, and the model said 0.91: sure and right costs **0.09**.", one(chances[9], 1, None))
step("Cancelled after 3 weeks, but the model said only 0.24: unsure and wrong costs **1.45**.", one(chances[6], 1, "1.45"))
step("Stayed after 6 weeks, and the model said 0.72 to cancel: that costs **1.27**.", one(chances[5], 0, "1.27"))
step("Had a model said 0.99 for a subscriber who stayed, sure and wrong would cost **4.61**.", one(0.99, 0, "4.61"))
step(
    "The **log loss** is the mean over the ten subscribers, on the data it was trained on: **0.47**.",
    plot(
        *AXES,
        groups=GROUPS,
        points=[point(p, l, GROUPS[0] if y else GROUPS[1]) for p, l, y in zip(chances, losses, CANCELLED)],
        lines=CURVES,
    ),
)
