"""With two features, the 50% line of a logistic regression is a straight boundary between the
subscribers it says cancel and those it says stay."""

import math
import random

from visuals import column, line, plot, point, side, still

rng = random.Random(5)
GROUPS = ("cancelled", "stayed")
AXES = ("weeks since last box", 0, 8), ("average stars", 1, 5)


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


# 24 subscribers, made up from an assumed rule: longer away and lower stars, more cancel.
subscribers = []
while len(subscribers) < 24:
    away, stars = rng.randint(0, 8), round(rng.uniform(1.2, 4.9), 1)
    cancelled = rng.random() < sigmoid(1.1 * away - 1.6 * stars + 1.2)
    if all((away, stars) != (x1, x2) for x1, x2, _ in subscribers):  # no two in one place
        subscribers.append((away, stars, cancelled))


def logistic(rows, rate=0.1, rounds=20_000):
    """Logistic regression by gradient descent: w1·x1 + w2·x2 + b is the score."""
    w1 = w2 = b = 0.0
    for _ in range(rounds):
        g1 = g2 = gb = 0.0
        for x1, x2, y in rows:
            error = sigmoid(w1 * x1 + w2 * x2 + b) - y
            g1, g2, gb = g1 + error * x1, g2 + error * x2, gb + error
        n = len(rows)
        w1, w2, b = w1 - rate * g1 / n, w2 - rate * g2 / n, b - rate * gb / n
    return w1, w2, b


w1, w2, b = logistic(subscribers)
wrong = [(x1, x2, y) for x1, x2, y in subscribers if (w1 * x1 + w2 * x2 + b > 0) != y]
assert (round(w1, 2), round(w2, 2), round(b, 1)) == (1.57, -2.54, 1.3)
assert len(wrong) == 2 and sum(y for *_, y in subscribers) == 10
assert round(math.exp(w2), 2) == 0.08  # each star more multiplies the odds by this


def at(chance):
    """The line where the model gives this chance: the score is log(chance / (1 − chance))."""
    z = math.log(chance / (1 - chance))
    middle = chance == 0.5
    return line(lambda x: (z - w1 * x - b) / w2, name="50%" if middle else None, dashed=not middle, mark="now" if middle else None)


still(
    "24 subscribers. Below the 50% line the model says the subscriber cancels, above it that they stay; between the dashed 10% and 90% lines it is unsure. The 2 ringed are on the wrong side.",
    column(
        plot(
            *AXES,
            groups=GROUPS,
            points=[point(x1, x2, GROUPS[0] if y else GROUPS[1], mark="bad" if (x1, x2, y) in wrong else None) for x1, x2, y in subscribers],
            lines=[at(0.1), at(0.5), at(0.9)],
            areas=[side((w1, w2, b), group=GROUPS[0]), side((-w1, -w2, -b), group=GROUPS[1])],
        )
    ),
)
