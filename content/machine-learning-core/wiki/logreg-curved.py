"""When the subscribers who cancel sit in a band, a straight boundary can't hold them; one new feature,
the square of the distance from week 6, bends the boundary round them."""

import math
import random

from visuals import column, line, over, plot, point, still, under

rng = random.Random(4)
GROUPS = ("cancelled", "stayed")
AXES = ("weeks subscribed", 0, 16), ("average stars", 1, 5)
MIDDLE = 6  # the discount of the first boxes ends after week 6, and many who leave go soon after


def sigmoid(z):
    return 1 / (1 + math.exp(-max(min(z, 50), -50)))


# 30 subscribers, made up from an assumed rule: a band of weeks where those with low stars cancel.
subscribers = []
while len(subscribers) < 30:
    weeks, stars = rng.randint(0, 16), round(rng.uniform(1.2, 4.9), 1)
    cancelled = rng.random() < sigmoid(7 - 1.6 * stars - 0.3 * (weeks - MIDDLE) ** 2)
    if all((weeks, stars) != (a, s) for a, s, _ in subscribers):  # no two in one place
        subscribers.append((weeks, stars, cancelled))


def solve(a, v):
    """Solves a·d = v for d, by elimination."""
    n = len(v)
    rows = [r[:] + [x] for r, x in zip(a, v)]
    for c in range(n):
        top = max(range(c, n), key=lambda r: abs(rows[r][c]))
        rows[c], rows[top] = rows[top], rows[c]
        for r in range(n):
            if r != c:
                f = rows[r][c] / rows[c][c]
                rows[r] = [x - f * y for x, y in zip(rows[r], rows[c])]
    return [rows[i][n] / rows[i][i] for i in range(n)]


def logistic(rows, features, rounds=40):
    """Logistic regression by Newton's steps on the log loss; the last weight is the bias."""
    xs = [features(a, s) + [1] for a, s, _ in rows]
    ys = [y for *_, y in rows]
    w = [0.0] * len(xs[0])
    for _ in range(rounds):
        grad = [0.0] * len(w)
        hess = [[0.0] * len(w) for _ in w]
        for x, y in zip(xs, ys):
            p = sigmoid(sum(a * b for a, b in zip(w, x)))
            for i in range(len(w)):
                grad[i] += (p - y) * x[i]
                for j in range(len(w)):
                    hess[i][j] += p * (1 - p) * x[i] * x[j]
        w = [a - d for a, d in zip(w, solve(hess, grad))]
    return w


def straight(a, s):
    return [a, s]


def bent(a, s):
    return [a, s, (a - MIDDLE) ** 2]


ws, wb = logistic(subscribers, straight), logistic(subscribers, bent)


def score(w, features, a, s):
    return sum(x * y for x, y in zip(w, features(a, s) + [1]))


def wrong(w, features):
    return [(a, s, y) for a, s, y in subscribers if (score(w, features, a, s) > 0) != y]


bad_straight, bad_bent = wrong(ws, straight), wrong(wb, bent)
assert (len(bad_straight), len(bad_bent), sum(y for *_, y in subscribers)) == (11, 2, 10)
assert ws[1] < 0 and wb[1] < 0 and wb[2] < 0  # fewer stars, more cancel; the bend is a hump
assert all(abs(x) < 5 for x in wb)  # the groups overlap, so the weights stay finite


def edge_straight(a):
    """The stars where the straight model's score is 0."""
    return -(ws[0] * a + ws[2]) / ws[1]


def edge_bent(a):
    return -(wb[0] * a + wb[2] * (a - MIDDLE) ** 2 + wb[3]) / wb[1]


def drawn(edge, bad):
    return plot(
        *AXES,
        groups=GROUPS,
        points=[point(a, s, GROUPS[0] if y else GROUPS[1], mark="bad" if (a, s, y) in bad else None) for a, s, y in subscribers],
        lines=[line(edge)],
        areas=[under(edge, group=GROUPS[0]), over(edge, group=GROUPS[1])],
    )


still(
    f"30 subscribers; those who cancelled (circles) sit in a band of weeks. A straight line gets {len(bad_straight)} wrong, and with (weeks − 6)² as one more feature, {len(bad_bent)}.",
    column(drawn(edge_straight, bad_straight), title="A straight line", note="weeks, stars"),
    column(drawn(edge_bent, bad_bent), title="With (weeks − 6)²", note="weeks, stars, (weeks − 6)²"),
)
