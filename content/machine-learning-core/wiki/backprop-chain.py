"""The chain rule on one path: the loss's slope for the weight w₁₁ is the product of each step's
own slope, and a nudge of w₁₁ gives the same number."""

import math

from visuals import column, records, still

X, Y = (2, -1), 0
W1, B1, V, C = [[0.5, -1], [1, 1]], [-1, 1], [1, -1], 1


def loss(w11):
    a = [w11 * X[0] + W1[0][1] * X[1] + B1[0], W1[1][0] * X[0] + W1[1][1] * X[1] + B1[1]]
    h = [max(t, 0) for t in a]
    p = 1 / (1 + math.exp(-(V[0] * h[0] + V[1] * h[1] + C)))
    return -math.log(1 - p) if Y == 0 else -math.log(p)


slopes = [("L from z", 0.5), ("z from h₁", V[0]), ("h₁ from its sum", 1), ("sum from w₁₁", X[0])]
assert slopes[0][1] == 1 / (1 + math.exp(0)) - Y  # ŷ − y at z = 0
products, so_far = [], 1
for _, s in slopes:
    so_far *= s
    products.append(so_far)
assert products == [0.5, 0.5, 0.5, 1]
e = 0.001
nudge = (loss(0.5 + e) - loss(0.5 - e)) / (2 * e)
assert f"{nudge:.4f}" == "1.0000"

rows = [[name, f"{s:g}", f"{p:g}"] for (name, s), p in zip(slopes, products)]
rows.append(["nudged w₁₁", "±0.001", f"{nudge:.4f}"])
still(
    "w₁₁'s gradient is the steps' own slopes multiplied: 0.5 × 1 × 1 × 2 = 1. A nudge gives 1.0000.",
    column(records(["step", "own slope", "so far"], rows, focus="so far", now=4), title="From the loss back to w₁₁"),
)
