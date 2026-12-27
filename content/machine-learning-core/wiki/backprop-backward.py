"""The backward pass of the network of `backprop-forward`: each step's own slope, multiplied on the
way back, gives the loss's slope for all nine weights and biases. They are checked against
finite differences, and one step of gradient descent lowers the loss."""

import math

from visuals import Drawing, step

X, Y = (2, -1), 0
W1, B1 = [[0.5, -1], [1, 1]], [-1, 1]
V, C = [1, -1], 1
RATE = 0.1  # η


def signed(v):
    return f"{v:g}".replace("-", "−")


def loss_of(W1, B1, V, C):
    a = [w1 * X[0] + w2 * X[1] + b for (w1, w2), b in zip(W1, B1)]
    h = [max(t, 0) for t in a]
    z = sum(v * t for v, t in zip(V, h)) + C
    p = 1 / (1 + math.exp(-z))
    return a, h, p, -(Y * math.log(p) + (1 - Y) * math.log(1 - p))


a, h, p, loss = loss_of(W1, B1, V, C)

# Backward, one step at a time.
dz = p - Y  # σ followed by the log loss: the slope for z is ŷ − y
dV, dC = [dz * t for t in h], dz
dh = [dz * v for v in V]
da = [g * (t > 0) for g, t in zip(dh, a)]  # ReLU's own slope: 1 above 0, 0 below
dW1 = [[g * X[0], g * X[1]] for g in da]
dB1 = list(da)
assert dz == 0.5 and dV == [0.5, 1] and dh == [0.5, -0.5] and da == dh
assert dW1 == [[1, -0.5], [-1, 0.5]] and dB1 == [0.5, -0.5] and dC == 0.5
# x₁ feeds both neurons, so its slope is the sum of two: 0.5 × 0.5 + (−0.5) × 1.
assert da[0] * W1[0][0] + da[1] * W1[1][0] == -0.25


# The same nine slopes from finite differences: nudge one number up and down, and see the loss move.
def nudged(where, i, j, by):
    params = [[row[:] for row in W1], B1[:], V[:], [C]]
    if j is None:
        params[where][i] += by
    else:
        params[where][i][j] += by
    return loss_of(params[0], params[1], params[2], params[3][0])[3]


def numeric(where, i, j=None, e=1e-6):
    return (nudged(where, i, j, e) - nudged(where, i, j, -e)) / (2 * e)


worked = {(0, i, j): dW1[i][j] for i in (0, 1) for j in (0, 1)}
worked |= {(1, i, None): dB1[i] for i in (0, 1)} | {(2, i, None): dV[i] for i in (0, 1)} | {(3, 0, None): dC}
assert len(worked) == 9 and all(abs(numeric(*k) - g) < 1e-6 for k, g in worked.items())

# One step of gradient descent: each number moves η times its slope, the other way.
W1n = [[w - RATE * g for w, g in zip(row, grow)] for row, grow in zip(W1, dW1)]
B1n = [b - RATE * g for b, g in zip(B1, dB1)]
Vn, Cn = [v - RATE * g for v, g in zip(V, dV)], C - RATE * dC
assert [[round(w, 10) for w in row] for row in W1n] == [[0.4, -0.95], [1.1, 0.95]]
assert [round(b, 10) for b in B1n] == [-1.05, 1.05] and [round(v, 10) for v in Vn] == [0.95, -1.1] and Cn == 0.95
an, hn, pn, lossn = loss_of(W1n, B1n, Vn, Cn)
assert [round(t, 10) for t in hn] == [0.7, 2.3] and round(pn, 3) == 0.286
assert round(loss, 3) == 0.693 and round(lossn, 3) == 0.337

NODES = {"x1": ("x₁", 0, 1), "x2": ("x₂", 0, 3), "h1": ("h₁", 2, 1), "h2": ("h₂", 2, 3), "y": ("ŷ", 4, 2), "L": ("L", 7, 2)}
EDGES = [("x1", "h1"), ("x2", "h1"), ("x1", "h2"), ("x2", "h2"), ("h1", "y"), ("h2", "y"), ("y", "L")]
g = Drawing([{"id": k, "text": t, "x": x, "y": y} for k, (t, x, y) in NODES.items()], EDGES, directed=True)
labels = {"x1": signed(X[0]), "x2": signed(X[1]), "L": f"{loss:.3f}", "y": f"slope {signed(dz)}"}

step("Back from the loss: with σ and the log loss, the slope for the sum z is ŷ − y = 0.5 − 0 = 0.5.", g.draw(now="y", labels=labels))
labels |= {("h1", "y"): signed(dV[0]), ("h2", "y"): signed(dV[1])}
step("An output weight's gradient is 0.5 times what it multiplied: 0.5 × h₁ = 0.5, and 0.5 × h₂ = 1.", g.draw(now=[("h1", "y"), ("h2", "y")], labels=labels))
labels |= {"h1": f"slope {signed(dh[0])}", "h2": f"slope {signed(dh[1])}"}
step("Back to h₁: 0.5 times its weight 1 is 0.5. Back to h₂: 0.5 × (−1) = −0.5.", g.draw(now=["h1", "h2"], labels=labels))
step("ReLU's own slope is 1 where its sum was above 0, as both were (1 and 2): 0.5 and −0.5 pass.", g.draw(now=["h1", "h2"], done="y", labels=labels))
step("Into h₁, 0.5 times each input: 0.5 × 2 = 1 and 0.5 × (−1) = −0.5, and 0.5 for its bias.", g.draw(now=[("x1", "h1"), ("x2", "h1")], labels=labels))
step("Into h₂, −0.5 times each: −0.5 × 2 = −1 and −0.5 × (−1) = 0.5, and −0.5 for its bias.", g.draw(now=[("x1", "h2"), ("x2", "h2")], labels=labels))
after = {"x1": signed(X[0]), "x2": signed(X[1]), "h1": signed(round(hn[0], 3)), "h2": signed(round(hn[1], 3)), "y": f"{pn:.3f}", "L": f"{lossn:.3f}"}
step("One step, η = 0.1: each number loses 0.1 × its gradient. The loss falls to **0.337**.", g.draw(done="L", labels=after))
