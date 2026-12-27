"""The size of the numbers a network passes on, layer by layer, for starting weights too small, about right and too large.
10 layers of 32 neurons, a batch of 20 inputs of spread 1; ReLU with He weights, tanh with Xavier weights."""

import math
import random

from visuals import column, line, plot, still

N, LAYERS, BATCH = 32, 10, 20


def sizes(act, sd, seed=1):
    """The root of the mean square of the numbers a layer passes on, for the input and each layer."""
    r = random.Random(seed)
    X = [[r.gauss(0, 1) for _ in range(N)] for _ in range(BATCH)]
    found, slopes = [1.0], []
    for _ in range(LAYERS):
        W = [[r.gauss(0, sd) for _ in range(N)] for _ in range(N)]
        X = [[math.tanh(z) if act == "tanh" else max(z, 0) for z in (sum(w * x for w, x in zip(row, xs)) for row in W)] for xs in X]
        values = [h for xs in X for h in xs]
        found.append(math.sqrt(sum(h * h for h in values) / len(values)))
        slopes.append(sum(1 - h * h for h in values) / len(values) if act == "tanh" else None)  # tanh's slope is 1 − h²
    sizes.slope = slopes[-1]
    return found


def sizes_deep(act, sd, layers, seed=1):
    """`sizes` for any number of layers."""
    global LAYERS
    keep, LAYERS = LAYERS, layers
    try:
        return sizes(act, sd, seed)
    finally:
        LAYERS = keep


def default_linear(seed, with_bias):
    """The size after 10 ReLU layers of 32 with nn.Linear's default start: uniform in ±1/√32, the biases too if `with_bias`."""
    r = random.Random(seed)
    X = [[r.gauss(0, 1) for _ in range(N)] for _ in range(BATCH)]
    a = 1 / math.sqrt(N)
    for _ in range(LAYERS):
        W = [[r.uniform(-a, a) for _ in range(N)] for _ in range(N)]
        b = [r.uniform(-a, a) if with_bias else 0.0 for _ in range(N)]
        X = [[max(z + bb, 0) for z, bb in zip((sum(w * x for w, x in zip(row, xs)) for row in W), b)] for xs in X]
    values = [h for xs in X for h in xs]
    return math.sqrt(sum(h * h for h in values) / len(values))


HE, XAVIER = math.sqrt(2 / N), math.sqrt(2 / (N + N))  # the spread of weights: 2 / inputs for ReLU, 2 / (inputs + outputs) for tanh
assert (round(HE, 3), round(XAVIER, 3)) == (0.25, 0.177)
CASES = {
    "relu": [("too small", 0.05), ("He", HE), ("too large", 0.6)],
    "tanh": [("too small", 0.02), ("Xavier", XAVIER), ("too large", 1.0)],
}
found, slope = {}, {}
for act, cases in CASES.items():
    found[act] = []
    for name, sd in cases:
        found[act].append((name, sd, sizes(act, sd)))
        slope[(act, name)] = sizes.slope
# tanh's mean slope in layer 10: near 1 where the numbers are small, and 0.15 where they sit at the top of the curve.
assert [round(slope[("tanh", n)], 2) for n in ("too small", "Xavier", "too large")] == [1.0, 0.95, 0.15]

# Starts 0 to 99, 10 layers each, run once with these settings: the size after layer 10, lowest, median and highest.
OVER_100_STARTS = {
    ("relu", "too small"): (2.3e-8, 7.5e-8, 3.8e-7), ("relu", "He"): (0.23, 0.73, 3.7), ("relu", "too large"): (1.4e3, 4.6e3, 2.4e4),
    ("tanh", "too small"): (2.1e-10, 3.3e-10, 6.0e-10), ("tanh", "Xavier"): (0.17, 0.22, 0.31), ("tanh", "too large"): (0.90, 0.92, 0.94),
}  # fmt: skip
for act, runs in found.items():
    for name, sd, sized in runs:
        low, middle, high = OVER_100_STARTS[(act, name)]
        assert low <= sized[-1] <= high, (act, name, sized[-1])  # start 1 is within what 100 starts give


# Xavier's size falls slowly with depth: start 1 after 30 layers, and the lowest, median and highest of 100 starts (run once).
XAVIER_30 = (0.059, 0.106, 0.176)
assert round(sizes_deep("tanh", XAVIER, 30)[-1], 2) == 0.10 and XAVIER_30[0] <= sizes_deep("tanh", XAVIER, 30)[-1] <= XAVIER_30[2]
# PyTorch's nn.Linear starts weights and biases uniformly in ±1/√inputs: a weight spread of 1/√(3 × 32) = 0.102. Ten ReLU layers of 32,
# the size after layer 10: weights alone, and with the biases too (lowest, median and highest of 100 starts, run once).
LINEAR = {False: (3.2e-5, 1.1e-4, 2.7e-4), True: (0.050, 0.075, 0.109)}
for with_bias, (low, middle, high) in LINEAR.items():
    assert low <= default_linear(1, with_bias) <= high, with_bias
assert round(1 / math.sqrt(3 * N), 3) == 0.102


def log10(v):
    return round(math.log10(v), 3)


def drawn(act, top, floor, hook):
    lines = [line([(k, max(log10(v), floor)) for k, v in enumerate(sized)], name=name) for name, _, sized in found[act]]
    # Size 1, the input's: dashed, with a hook up at the left, on the axis, where its name has room.
    lines.append(line([(LAYERS, 0.0), (0, 0.0), (0, hook)], dashed=True, name="input's size"))
    return plot(("layer", 0, LAYERS), ("log₁₀ of the size", floor, top), lines=lines)


still(
    "How big the numbers a layer passes on are, after each layer, from an input of size 1. Too small: they fade to nothing. "
    "Too large: ReLU's grow, and tanh's sit at the top of the curve.",
    column(drawn("relu", 4, -8, 2.6), title="ReLU, std 0.05, 0.25 (He), 0.6"),
    column(drawn("tanh", 1.5, -10, 1.0), title="tanh, std 0.02, 0.177 (Xavier), 1"),
)
