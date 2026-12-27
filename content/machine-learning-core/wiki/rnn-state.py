"""A recurrent network reads cold room 3's readings one at a time into one number, its state h: the
same two weights at every step. The weights are made up."""

import math

from visuals import Drawing, step

WX, WH = 1.2, 0.9  # the weight of a reading, and of the last state
# °C above the 1 °C the room is kept at, 10 minutes apart.
X = [0.4, 0.9, 1.5, 0.6]

h = [0.0]
for x in X:
    h.append(math.tanh(WX * x + WH * h[-1]))
assert [round(v, 2) for v in h] == [0.0, 0.45, 0.9, 0.99, 0.92]
# The state after the last reading is not the last reading: it holds the big one before it too.
assert h[4] > math.tanh(WX * X[3])  # 0.92 against 0.62, what the last reading alone would give

NODES = [{"id": "h0", "text": "h₀", "x": 0, "y": 1}]
NODES += [{"id": f"x{t}", "text": f"x{'₁₂₃₄'[t - 1]}", "x": t, "y": 0} for t in range(1, 5)]
NODES += [{"id": f"h{t}", "text": f"h{'₁₂₃₄'[t - 1]}", "x": t, "y": 1} for t in range(1, 5)]
EDGES = [(f"x{t}", f"h{t}") for t in range(1, 5)] + [(f"h{t - 1}", f"h{t}") for t in range(1, 5)]
g = Drawing(NODES, EDGES, directed=True)


def number(v):
    return f"{v:.2f}".replace("-", "−")


def labels(upto):
    found = {f"x{t}": f"{X[t - 1]}" for t in range(1, 5)}
    found |= {"h0": "0"} | {f"h{t}": number(h[t]) for t in range(1, upto + 1)}
    return found


step(
    "Readings of cold room 3 come one at a time, in °C above its 1 °C. The state h starts at 0.",
    g.draw(open="h0", labels=labels(0)),
)
step(
    "x₁ = 0.4: h₁ = tanh(1.2 × 0.4 + 0.9 × 0) = 0.45. The state now holds the first reading.",
    g.draw(now=["x1", "h1"], labels=labels(1)),
)
step(
    "x₂ = 0.9: h₂ = tanh(1.2 × 0.9 + 0.9 × 0.45) = 0.90, from the new reading and the old state.",
    g.draw(now=["x2", "h2", ("h1", "h2")], labels=labels(2)),
)
step(
    "x₃ = 1.5, a door opened: h₃ = tanh(1.8 + 0.9 × 0.90) = 0.99. The same weights 1.2 and 0.9 each time.",
    g.draw(now=["x3", "h3", ("h2", "h3")], labels=labels(3)),
)
step(
    "x₄ = 0.6: h₄ = 0.92, which still holds the big reading. One number stands for all four readings.",
    g.draw(now=["x4", "h4", ("h3", "h4")], labels=labels(4)),
)
