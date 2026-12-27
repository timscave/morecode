"""Attention for the three tokens of attn-qkv, term by term: the scores divided by √dₖ, softmax row
by row, and the weights times the values. Then why the square root, measured on random vectors."""

import math
import random

from visuals import column, grid, matrix, records, still

TOKENS = ["frost", "kills", "basil"]
Q = [[1, -1, 1, 0], [-1, 1, -1, 1], [0, 0, 1, -1]]  # as in attn-qkv, made up
K = [[-1, 1, 2, 2], [1, 0, 2, 2], [0, 2, 1, -1]]
V = [[1, 0], [1, 0], [2, 1]]  # made up, 2 numbers each
D = len(Q[0])
S = [[sum(a * b for a, b in zip(q, k)) for k in K] for q in Q]
SCALED = [[s / math.sqrt(D) for s in row] for row in S]
assert math.sqrt(D) == 2 and SCALED == [[0, 1.5, -0.5], [1, -0.5, 0], [0, 0, 1]]


def softmax(scores):
    powers = [math.exp(s) for s in scores]
    return [p / sum(powers) for p in powers]


A = [softmax(row) for row in SCALED]
OUT = [[sum(w * v[j] for w, v in zip(row, V)) for j in range(2)] for row in A]
# What the page prints adds up: each row of weights to 1, and the printed weights times V give the
# printed output.
shown = [[round(w, 2) for w in row] for row in A]
assert shown == [[0.16, 0.74, 0.10], [0.63, 0.14, 0.23], [0.21, 0.21, 0.58]]
assert all(abs(sum(row) - 1) < 1e-9 for row in shown)
for row, out in zip(shown, OUT):
    again = [sum(w * v[j] for w, v in zip(row, V)) for j in range(2)]
    assert [round(x, 2) for x in again] == [round(x, 2) for x in out]
assert [[round(x, 2) for x in row] for row in OUT] == [[1.10, 0.10], [1.23, 0.23], [1.58, 0.58]]


# Why √dₖ: if the numbers of q and k are independent, with mean 0 and variance 1, q·k has mean 0
# and variance dₖ, so its spread (standard deviation) is √dₖ. Measured on random vectors, seed 128.
def measured(d, rng, draws=3000, keys=8):
    dots, top, top_scaled = [], 0.0, 0.0
    for _ in range(draws):
        q = [rng.gauss(0, 1) for _ in range(d)]
        scores = [sum(a * rng.gauss(0, 1) for a in q) for _ in range(keys)]
        dots += scores
        top += max(softmax([s - max(scores) for s in scores]))
        top_scaled += max(softmax([(s - max(scores)) / math.sqrt(d) for s in scores]))
    spread = math.sqrt(sum(x * x for x in dots) / len(dots))
    return spread, top / draws, top_scaled / draws


rng = random.Random(128)
spread4, top4, scaled4 = measured(4, rng)
spread128, top128, scaled128 = measured(128, rng)
assert abs(spread4 - 2) < 0.1 and abs(spread128 - math.sqrt(128)) < 0.3
assert round(math.sqrt(128), 1) == 11.3
assert 0.88 < top128 < 0.94 and 0.32 < scaled128 < 0.40 and 0.32 < scaled4 < 0.40
ROWS = [
    ["4", "2.0", f"{top4:.2f}", f"{scaled4:.2f}"],
    ["128", "11.3", f"{top128:.2f}", f"{scaled128:.2f}"],
]

still(
    "Scores ÷ √4 = 2, softmax along each row, then weights × V. Without the √, long random vectors give one key nearly all the weight.",
    column(
        matrix(
            grid(SCALED, "QKᵀ ÷ √dₖ", rows=TOKENS, cols=TOKENS, scale=(-3, 3), digits=1),
            grid(A, "softmax", rows=TOKENS, cols=TOKENS, scale=(0, 1)),
            signs="→",
        ),
        records(["dₖ", "q·k spread", "top", "scaled"], ROWS, focus="scaled", now=1),
        title="1. Scale, then softmax",
        note="top: the largest of 8 weights, on average over 3,000 random queries. scaled: the same with the scores ÷ √dₖ.",
    ),
    column(
        matrix(
            grid(A, "weights", rows=TOKENS, cols=TOKENS, scale=(0, 1)),
            grid(V, "V", rows=TOKENS, scale=(0, 2), digits=0),
            grid(OUT, "output", rows=TOKENS, scale=(0, 2)),
            signs="×=",
        ),
        title="2. Weights × V",
    ),
)
