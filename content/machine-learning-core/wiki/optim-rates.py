"""The same network trained with three learning rates: the loss on the 40 apples against the step. A long run of
20 starts is kept as numbers below, with one short run to check them."""

import math
import random
import statistics

from visuals import column, line, plot, records, still

GROUPS = ("kept well", "went bad")
TARGET, SPREAD = (13, 7), (1.5, 1.0)


def apples(seed=3):
    """The 40 apples of `net-rings`: 20 within 0.95 units of the target, 20 between 1.45 and 2.3 units from it."""
    rng = random.Random(seed)
    found = []
    for i in range(40):
        far = rng.uniform(0.0, 0.95) if i < 20 else rng.uniform(1.45, 2.3)
        angle = rng.uniform(0, 2 * math.pi)
        found.append((round(TARGET[0] + SPREAD[0] * far * math.cos(angle), 1), round(TARGET[1] + SPREAD[1] * far * math.sin(angle), 1), i < 20))
    return found


DATA = [((s - TARGET[0]) / SPREAD[0], (f - TARGET[1]) / SPREAD[1], kept) for s, f, kept in apples()]
HIDDEN = 8


def sigmoid(z):
    return 0.0 if z < -50 else 1 / (1 + math.exp(-z))


def train(seed, rate, rounds, every=100):
    """Gradient descent on the log loss of all 40 apples at each step: 8 ReLU neurons, then σ. Returns the loss every `every` steps."""
    rng = random.Random(seed)
    W = [[rng.gauss(0, 1), rng.gauss(0, 1)] for _ in range(HIDDEN)]
    B, V, c, n, curve = [0.0] * HIDDEN, [rng.gauss(0, 1) for _ in range(HIDDEN)], 0.0, len(DATA), []
    for k in range(rounds + 1):
        if k % every == 0:
            total = 0.0
            for x1, x2, kept in DATA:
                h = [max(w1 * x1 + w2 * x2 + b, 0) for (w1, w2), b in zip(W, B)]
                p = min(max(sigmoid(sum(v * t for v, t in zip(V, h)) + c), 1e-12), 1 - 1e-12)
                total -= math.log(p if kept else 1 - p)
            curve.append(total / n)
        if k == rounds:
            break
        gW, gB, gV, gc = [[0, 0] for _ in W], [0] * HIDDEN, [0] * HIDDEN, 0
        for x1, x2, kept in DATA:
            a = [w1 * x1 + w2 * x2 + b for (w1, w2), b in zip(W, B)]
            h = [max(t, 0) for t in a]
            e = sigmoid(sum(v * t for v, t in zip(V, h)) + c) - kept
            gc += e
            for j in range(HIDDEN):
                gV[j] += e * h[j]
                d = e * V[j] * (a[j] > 0)
                gW[j][0], gW[j][1], gB[j] = gW[j][0] + d * x1, gW[j][1] + d * x2, gB[j] + d
        for j in range(HIDDEN):
            W[j] = [W[j][0] - rate * gW[j][0] / n, W[j][1] - rate * gW[j][1] / n]
            B[j] -= rate * gB[j] / n
        V = [v - rate * g / n for v, g in zip(V, gV)]
        c -= rate * gc / n
    train.neurons_on = sum(any(w1 * x1 + w2 * x2 + b > 0 for x1, x2, _ in DATA) for (w1, w2), b in zip(W, B))
    return curve


# Starts 0 to 19, 2,000 steps each, run once with this script's settings (about 30 seconds in all): the loss of
# start 0 every 100 steps, the loss of all 20 after 2,000 steps, and in how many the loss rose by more than 5% between two checks.
KEPT = {
    0.005: ([2.255, 1.099, 0.761, 0.654, 0.587, 0.537, 0.496, 0.461, 0.429, 0.397, 0.369, 0.346, 0.325, 0.305, 0.288, 0.271, 0.256, 0.241, 0.226, 0.213, 0.201], [0.201, 0.345, 0.313, 0.223, 0.139, 0.356, 0.175, 0.262, 0.249, 0.199, 0.17, 0.178, 0.331, 0.25, 0.22, 0.247, 0.298, 0.188, 0.19, 0.213], 0),
    0.5: ([2.255, 0.024, 0.01, 0.006, 0.005, 0.004, 0.003, 0.002, 0.002, 0.002, 0.002, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001], [0.001, 0.001, 0.001, 0.002, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001], 0),
    20: ([2.255, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471, 2.471], [2.471, 1.879, 2.578, 1.135, 0.868, 2.471, 2.471, 2.471, 2.578, 2.362, 0.565, 2.752, 0.695, 0.851, 2.471, 2.036, 2.471, 0.421, 2.304, 0.449], 16),
}  # fmt: skip
for rate, (curve, finals, rises) in KEPT.items():
    assert len(curve) == 21 and len(finals) == 20 and curve[0] == 2.255
    assert round(train(0, rate, 200)[1], 3) == curve[1] and round(train(0, rate, 200)[2], 3) == curve[2]  # the first steps, run again
    assert curve[-1] == finals[0]
assert [KEPT[r][2] for r in KEPT] == [0, 0, 16]
# With η = 20 the loss is 2.471 from step 100 to step 2,000 in start 0, and after 200 steps no neuron is on for any of the 40 apples,
# so no gradient reaches a weight. With η = 0.5 some are on.
assert set(KEPT[20][0][1:]) == {2.471}
train(0, 20, 200)
assert train.neurons_on == 0
train(0, 0.5, 200)
assert train.neurons_on > 0
assert (sum(f > 2.2 for f in KEPT[20][1]), sum(f < 1 for f in KEPT[20][1])) == (11, 6)  # above 2.2 in 11 starts, below 1 in 6
spread = {r: (min(KEPT[r][1]), statistics.median(KEPT[r][1]), max(KEPT[r][1])) for r in KEPT}
assert [round(v, 2) for v in spread[0.005]] == [0.14, 0.22, 0.36]
assert [round(v, 3) for v in spread[0.5]] == [0.001, 0.001, 0.002]
assert [round(v, 2) for v in spread[20]] == [0.42, 2.33, 2.75]

still(
    "Training loss of one network, 8 ReLU neurons on the 40 apples, from the same start (start 0, loss 2.26). "
    "η = 0.005 is slow, 0.5 reaches 0.001, and 20 jumps up to 2.47 and stays: every neuron is off. The axis is log₁₀ of the loss.",
    column(
        plot(
            ("step", 0, 2_000),
            ("log₁₀ of the loss", -3.5, 0.6),
            lines=[
                line([(100 * i, round(math.log10(v), 3)) for i, v in enumerate(KEPT[r][0])], name=f"η = {r:g}") for r in KEPT
            ]
            + [line([(0, 0.0), (1_000, 0.0)], dashed=True, name="loss 1")],
        ),
        title="Start 0",
    ),
    column(
        records(
            ["η", "start 0", "20 starts"],
            [
                ["0.005", "0.201", "0.14 to 0.36"],
                ["0.5", "0.001", "0.001 to 0.002"],
                ["20", "2.471", "0.42 to 2.75"],
            ],
            now=1,
        ),
        title="Loss after 2,000 steps",
        note="starts 0 to 19: the lowest to the highest",
    ),
)
