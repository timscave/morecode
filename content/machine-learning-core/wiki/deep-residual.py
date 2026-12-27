"""The size of the gradient layer by layer back from the output, in a stack of 20 layers of 16 neurons with σ and Xavier
weights: plain (h ← σ(Wh)) and with a residual connection (h ← h + σ(Wh)), one apple's 8 measures."""

import math
import random
import statistics

from visuals import line, plot, step

L, N = 20, 16


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def sizes(seed, residual):
    """The size of the loss's gradient at the state h after each layer, back from the last layer, as a share of its size
    at the last layer (index 0). The label is 0, and the output is σ of a weighted sum of the last state."""
    r = random.Random(seed)
    sd = math.sqrt(2 / (N + N))  # Xavier
    first = [[r.gauss(0, math.sqrt(2 / (8 + N))) for _ in range(8)] for _ in range(N)]
    Ws = [[[r.gauss(0, sd) for _ in range(N)] for _ in range(N)] for _ in range(L)]
    out = [r.gauss(0, math.sqrt(2 / (N + 1))) for _ in range(N)]
    x = [r.gauss(0, 1) for _ in range(8)]
    h = [sigmoid(sum(w * t for w, t in zip(row, x))) for row in first]
    sums = []
    for W in Ws:
        z = [sum(w * t for w, t in zip(row, h)) for row in W]
        sums.append(z)
        s = [sigmoid(t) for t in z]
        h = [a + b for a, b in zip(h, s)] if residual else s
    G = [(sigmoid(sum(w * t for w, t in zip(out, h))) - 0) * w for w in out]
    found = [math.sqrt(sum(g * g for g in G))]
    for W, z in zip(reversed(Ws), reversed(sums)):
        inner = [g * sigmoid(t) * (1 - sigmoid(t)) for g, t in zip(G, z)]  # back through σ
        through = [sum(W[j][k] * inner[j] for j in range(N)) for k in range(N)]  # back through the weights
        G = [a + b for a, b in zip(G, through)] if residual else through  # a residual layer adds the road around
        found.append(math.sqrt(sum(g * g for g in G)))
    return [v / found[0] for v in found]


plain, residual = sizes(0, False), sizes(0, True)
many = {r: [sizes(s, r) for s in range(50)] for r in (False, True)}
for r, one in ((False, plain), (True, residual)):  # start 0 is a usual start: within a factor of 4 of the median at 5, 10 and 20 layers back
    for k in (5, 10, 20):
        assert 0.25 < one[k] / statistics.median(run[k] for run in many[r]) < 4, (r, k)
assert [f"{max(run[20] for run in many[False]):.0e}", f"{min(run[20] for run in many[False]):.0e}"] == ["7e-13", "2e-14"]
assert 0.85 < min(run[20] for run in many[True]) and max(run[20] for run in many[True]) < 1.7
assert plain[20] < 1e-12 and 0.8 < residual[20] < 1.7


def picture(upto_plain, upto_residual):
    def drawn(values, upto, name):
        spots = [(min(k, upto), round(math.log10(values[min(k, upto)]), 3)) for k in range(L + 1)]
        return line(spots, name=name if upto else None)

    return plot(("layers back", 0, L), ("log₁₀ of the size", -14.5, 1), lines=[drawn(plain, upto_plain, "plain"), drawn(residual, upto_residual, "residual")])


def sci(v):
    exponent = math.floor(math.log10(v))
    return f"{v / 10**exponent:.1f} × 10{str(exponent).replace('-', '⁻').translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))}"


p = lambda k: sci(plain[k])  # noqa: E731
step("A plain stack: each layer is h ← σ(Wh), and the gradient is times σ's slope and the weights on each way back.", picture(0, 0))
step(f"Plain, one apple: 10 layers back **{p(10)}** of the last layer's, 20 back **{p(20)}**.", picture(L, 0))
step("A residual layer is h ← h + σ(Wh): the gradient goes back through the layer **and** around it, and the two add.", picture(L, 0))
step(f"With residual connections: 10 layers back **{residual[10]:.2f}**, and 20 back **{residual[20]:.2f}**: no shrinking.", picture(L, L))
