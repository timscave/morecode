"""The forward pass of a tiny network on one apple, up to its loss: two inputs, two ReLU neurons,
one output through σ, and the log loss."""

import math

from visuals import Drawing, step

X, Y = (2, -1), 0  # apple 118: 2 °Brix over the target sugar, 1 kg under the target firmness; it went soft
W1, B1 = [(0.5, -1), (1, 1)], [-1, 1]  # into h₁ and into h₂
V, C = (1, -1), 1  # into the output


def signed(v):
    return f"{v:g}".replace("-", "−")


def relu(z):
    return max(z, 0)


def forward(x, W1, B1, V, C):
    a = [w1 * x[0] + w2 * x[1] + b for (w1, w2), b in zip(W1, B1)]
    h = [relu(t) for t in a]
    z = sum(v * t for v, t in zip(V, h)) + C
    p = 1 / (1 + math.exp(-z))
    return a, h, z, p


a, h, z, p = forward(X, W1, B1, V, C)
loss = -(Y * math.log(p) + (1 - Y) * math.log(1 - p))
assert a == [1, 2] and h == [1, 2] and z == 0 and p == 0.5 and round(loss, 3) == 0.693

NODES = {"x1": ("x₁", 0, 1), "x2": ("x₂", 0, 3), "h1": ("h₁", 2, 1), "h2": ("h₂", 2, 3), "y": ("ŷ", 4, 2), "L": ("L", 7, 2)}
EDGES = [("x1", "h1"), ("x2", "h1"), ("x1", "h2"), ("x2", "h2"), ("h1", "y"), ("h2", "y"), ("y", "L")]
g = Drawing([{"id": k, "text": t, "x": x, "y": y} for k, (t, x, y) in NODES.items()], EDGES, directed=True)
known = {"x1": signed(X[0]), "x2": signed(X[1])}

step("Apple 118 comes in as x₁ = 2 and x₂ = −1. It went soft in store, so its label is y = 0.", g.draw(now=["x1", "x2"], labels=known))
known["h1"] = signed(h[0])
step("h₁ = ReLU(0.5 × 2 + (−1) × (−1) − 1) = ReLU(1) = 1.", g.draw(now="h1", labels=known))
known["h2"] = signed(h[1])
step("h₂ = ReLU(1 × 2 + 1 × (−1) + 1) = ReLU(2) = 2.", g.draw(now="h2", labels=known))
known["y"] = f"{p:g}"
step("The output's sum is z = 1 × 1 + (−1) × 2 + 1 = 0, and σ(0) gives ŷ = 0.5.", g.draw(now="y", labels=known))
known["L"] = f"{loss:.3f}"
step("Its log loss, with y = 0, is −log(1 − 0.5) = **0.693**: training makes this smaller.", g.draw(now="L", labels=known))
