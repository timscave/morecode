"""How big the gradient is, layer by layer back from the output: the bound 0.25 per sigmoid layer, then a real network
of 20 layers of 16 neurons with σ and Xavier weights, and the same with ReLU and He weights. One apple's 8 measures."""

import math
import random
import statistics

from visuals import bars, step

LAYERS, WIDTH = 20, 16
BACK = [0, 1, 2, 3, 10, 20]  # layers back from the output


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def sizes(seed, act, init, y=0):
    """The size (root of the sum of squares) of the loss's gradient at each layer's sum, from the output back, in a network
    of 8 inputs, 20 layers of 16 and one output with σ, on a random apple (8 numbers, mean 0 and spread 1) with label y."""
    r = random.Random(seed)
    dims = [8] + [WIDTH] * LAYERS + [1]
    Ws = []
    for nin, nout in zip(dims, dims[1:]):
        sd = math.sqrt(2 / (nin + nout)) if init == "xavier" else math.sqrt(2 / nin)  # Xavier: 2 / (in + out); He: 2 / in
        Ws.append([[r.gauss(0, sd) for _ in range(nin)] for _ in range(nout)])
    h, hs = [r.gauss(0, 1) for _ in range(8)], []
    for i, W in enumerate(Ws):
        hs.append(h)
        z = [sum(w * t for w, t in zip(row, h)) for row in W]
        h = [sigmoid(t) if act == "sigmoid" else max(t, 0) for t in z]
    d = [sigmoid(z[0]) - y]  # the log loss with σ: ŷ − y at the output's sum
    found = [abs(d[0])]
    for i in range(len(Ws) - 1, 0, -1):
        back = [sum(Ws[i][j][k] * d[j] for j in range(len(d))) for k in range(len(Ws[i][0]))]
        d = [b * t * (1 - t) if act == "sigmoid" else b * (t > 0) for b, t in zip(back, hs[i])]
        found.append(math.sqrt(sum(t * t for t in d)))
    return [found[k] / found[0] for k in BACK]


def sci(v):
    if v >= 0.01:
        return f"{v:.3g}"
    exponent = math.floor(math.log10(v))
    return f"{v / 10**exponent:.1f} × 10{str(exponent).replace('-', '⁻').translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))}"


def picture(values):
    # A bar's length is its number on one scale, so those below a thousandth of the top have none to see.
    return bars(*[(f"{k} back" if k else "output", v, sci(v), None, "now" if k == 20 else None) for k, v in zip(BACK, values)])


ideal = [0.25**k for k in BACK]
assert sci(ideal[3]) == "0.0156" and sci(ideal[5]) == "9.1 × 10⁻¹³"
sig = sizes(0, "sigmoid", "xavier")
relu = sizes(0, "relu", "he")
many = {
    kind: [sizes(s, *kind) for s in range(50)] for kind in (("sigmoid", "xavier"), ("relu", "he"))
}
usual = {kind: [statistics.median(r[i] for r in runs) for i in range(len(BACK))] for kind, runs in many.items()}
spread = {kind: (min(r[-1] for r in runs), max(r[-1] for r in runs)) for kind, runs in many.items()}
# Start 0 is a usual start: within a factor of 2 of the median at every distance, in both networks.
for kind, one in ((("sigmoid", "xavier"), sig), (("relu", "he"), relu)):
    assert all(0.5 < a / b < 2 for a, b in zip(one[1:], usual[kind][1:])), (kind, one, usual[kind])
assert 1e-14 < spread[("sigmoid", "xavier")][0] and spread[("sigmoid", "xavier")][1] < 1e-12
assert [f"{v:.1e}" for v in sig[-2:]] == ["5.6e-07", "1.9e-13"] and f"{usual[('sigmoid', 'xavier')][-1]:.1e}" == "2.0e-13"
assert [round(v, 3) for v in relu] == [1.0, 0.839, 0.804, 1.118, 0.303, 0.18]
assert round(usual[("relu", "he")][-1], 2) == 0.18 and round(spread[("relu", "he")][0], 3) == 0.002 and round(spread[("relu", "he")][1], 1) == 3.4

step(
    "σ's slope is at most 0.25. With each weight 1 and σ at its steepest, a gradient is times 0.25 for each layer back: **0.0156** 3 back.",
    picture(ideal),
)
step(
    "A real network, 20 layers of 16 neurons with σ and Xavier weights, one apple: 10 layers back **5.6 × 10⁻⁷** of the output's, 20 back **1.9 × 10⁻¹³**.",
    picture(sig),
)
step(
    "The same network with ReLU and He weights: 10 layers back **0.30** and 20 back **0.18**. Nothing shrinks by a fixed factor.",
    picture(relu),
)
