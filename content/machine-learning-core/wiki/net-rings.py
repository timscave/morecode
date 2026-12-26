"""40 apples by sugar and firmness: those that kept well in storage sit in the middle, the others
around them. A straight line can't part them; a network with three hidden neurons, trained here,
can. Each hidden neuron grows past one straight line, and the output weighs the three."""

import math
import random

from visuals import line, plot, point, side, step

GROUPS = ("kept well", "went bad")
AXES = ("sugar (°Brix)", 9, 17), ("firmness (kg)", 4, 10)
TARGET = (13, 7)  # the buyer's target: 13 °Brix and 7 kg
SPREAD = (1.5, 1.0)  # how far one unit of the network's inputs is on each axis


def apples(seed=3):
    """Assumed: the 20 that kept well are within 0.95 units of the target, the 20 others between
    1.45 and 2.3 units from it, in every direction."""
    rng = random.Random(seed)
    found = []
    for i in range(40):
        far = rng.uniform(0.0, 0.95) if i < 20 else rng.uniform(1.45, 2.3)
        angle = rng.uniform(0, 2 * math.pi)
        sugar = TARGET[0] + SPREAD[0] * far * math.cos(angle)
        firm = TARGET[1] + SPREAD[1] * far * math.sin(angle)
        found.append((round(sugar, 1), round(firm, 1), GROUPS[i >= 20]))
    return found


def inputs(sugar, firm):
    return (sugar - TARGET[0]) / SPREAD[0], (firm - TARGET[1]) / SPREAD[1]


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def train(points, hidden, seed, rate=0.5, rounds=4000):
    """Gradient descent on the log loss, every apple at each round. hidden = 0 is logistic
    regression: one straight line."""
    rng = random.Random(seed)
    W = [[rng.gauss(0, 1), rng.gauss(0, 1)] for _ in range(hidden)]
    B = [0.0] * hidden
    V = [rng.gauss(0, 1) for _ in range(hidden)] if hidden else [0.0, 0.0]
    c = 0.0
    data = [(*inputs(s, f), g == GROUPS[0]) for s, f, g in points]
    n = len(data)

    def forward(x1, x2):
        if not hidden:
            return [x1, x2], [1, 1]
        a = [w1 * x1 + w2 * x2 + b for (w1, w2), b in zip(W, B)]
        return [max(t, 0) for t in a], [t > 0 for t in a]

    for _ in range(rounds):
        gW, gB, gV, gc = [[0, 0] for _ in W], [0] * hidden, [0] * len(V), 0
        for x1, x2, kept in data:
            h, on = forward(x1, x2)
            e = sigmoid(sum(v * t for v, t in zip(V, h)) + c) - kept
            gc += e
            for j in range(len(V)):
                gV[j] += e * h[j]
            for j in range(hidden):
                d = e * V[j] * on[j]
                gW[j][0], gW[j][1], gB[j] = gW[j][0] + d * x1, gW[j][1] + d * x2, gB[j] + d
        for j in range(hidden):
            W[j] = [W[j][0] - rate * gW[j][0] / n, W[j][1] - rate * gW[j][1] / n]
            B[j] -= rate * gB[j] / n
        V = [v - rate * g / n for v, g in zip(V, gV)]
        c -= rate * gc / n

    def chance(sugar, firm):
        h, _ = forward(*inputs(sugar, firm))
        return sigmoid(sum(v * t for v, t in zip(V, h)) + c)

    return chance, (W, B, V, c)


points = apples()
assert sum(g == GROUPS[0] for *_, g in points) == 20


def wrong(chance):
    return [i for i, (s, f, g) in enumerate(points) if (chance(s, f) > 0.5) != (g == GROUPS[0])]


straight, (_, _, (v1, v2), c0) = train(points, hidden=0, seed=0)
missed = wrong(straight)
assert len(missed) == 13

net, (W, B, V, c) = train(points, hidden=3, seed=0)
assert wrong(net) == []
# The output is high only where every hidden neuron is low: all three output weights are below 0.
assert all(v < 0 for v in V) and c > 0
# Not every start finds it: of the starts 0 to 9, five get all 40 right, and one leaves 13 wrong.
assert [len(wrong(train(points, 3, seed)[0])) for seed in range(10)] == [0, 0, 3, 2, 2, 0, 0, 13, 3, 0]


def edge(a, b, k):
    """Where a·x₁ + b·x₂ + k >= 0, as a side in the plot's own units (sugar, firmness)."""
    A, Bb = a / SPREAD[0], b / SPREAD[1]
    return (A, Bb, k - A * TARGET[0] - Bb * TARGET[1])


def through(e):
    """The line where a side's sum is 0, as firmness against sugar."""
    return lambda s: -(e[0] * s + e[2]) / e[1]


def drawn(chance=None):
    return [point(s, f, g, mark="bad" if chance and (chance(s, f) > 0.5) != (g == GROUPS[0]) else None) for s, f, g in points]


def ray(angle, far):
    return tuple(TARGET[j] + SPREAD[j] * far * (math.cos(angle), math.sin(angle))[j] for j in (0, 1))


def boundary(count=72):
    """Where the network's chance is 50%, found on rays from the target, counterclockwise."""
    found = []
    for i in range(count):
        angle = 2 * math.pi * i / count
        lo, hi = 0.0, 4.0
        assert net(*ray(angle, lo)) > 0.5 and net(*ray(angle, hi)) < 0.5
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if net(*ray(angle, mid)) > 0.5 else (lo, mid)
        found.append(ray(angle, lo))
    return found


# At the target every hidden neuron is below 0, so off, and each is on beyond its line.
assert all(b < 0 for b in B)
units = [edge(w1, w2, b) for (w1, w2), b in zip(W, B)]
hidden_lines = [line(through(e)) for e in units]
ring = boundary()
# The side of each edge of the ring that holds the target: their overlap is the inside.
inside = side(
    *(
        (p[1] - q[1], q[0] - p[0], p[0] * q[1] - q[0] * p[1])
        for p, q in zip(ring, ring[1:] + ring[:1])
    ),
    group=GROUPS[0],
)
logistic = edge(v1, v2, c0)

step(
    "40 apples after 3 months in store. The circles kept well: sugar and firmness near the target.",
    plot(*AXES, groups=GROUPS, points=drawn()),
)
step(
    f"The best straight line, logistic regression, still has **{len(missed)} of 40** on the wrong side, ringed.",
    plot(*AXES, groups=GROUPS, points=drawn(straight), lines=[line(through(logistic))], areas=[side(logistic, group=GROUPS[0])]),
)
for n in (1, 2, 3):
    step(
        [
            "Hidden neuron 1 is 0 on the target's side of its line, and grows past it.",
            "Hidden neuron 2 grows past another straight line.",
            "Neuron 3 grows past a third. Near the target, all three are 0 or small.",
        ][n - 1],
        plot(*AXES, groups=GROUPS, points=drawn(), lines=hidden_lines[:n]),
    )
step(
    "The output weighs the three: kept well inside a shape that bends at their lines. **0 of 40** wrong.",
    plot(*AXES, groups=GROUPS, points=drawn(net), lines=[*hidden_lines, line([*ring, ring[0]], name="50%", mark="now")], areas=[inside]),
)
