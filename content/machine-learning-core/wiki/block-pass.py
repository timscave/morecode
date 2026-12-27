"""One token's vector through one pre-norm block: normalise, attention, add, normalise,
feed-forward, add. The block is small (vectors of d = 4 numbers, one head, a feed-forward layer
4 → 16 → 4) and its weights are drawn at random with a fixed seed, so the numbers are real sums of
an untrained block: they show the steps, not what a trained model would write. Each stage is
rounded to 2 decimals before the next, so the sums drawn add up."""

import math
import random

from visuals import grid, matrix, step

D, FF = 4, 16  # a token's vector, the feed-forward layer's width: 4 times d, as in Leafline's model
TOKENS = ["frost", "kills", "basil"]
X = {"frost": [1.2, -0.4, 0.8, 0.0], "kills": [-0.3, 1.0, 0.2, -0.9], "basil": [0.5, 0.3, -1.1, 0.7]}  # made up
rng = random.Random(2)


def weights(rows, cols, spread):
    return [[round(rng.gauss(0, spread), 1) for _ in range(cols)] for _ in range(rows)]


W_Q, W_K, W_V, W_O = (weights(D, D, 0.5) for _ in range(4))
W_1, W_2 = weights(D, FF, 0.5), weights(FF, D, 0.25)


def r2(vector):
    return [round(v, 2) for v in vector]


def times(vector, matrix_):
    return [sum(vector[i] * matrix_[i][j] for i in range(len(vector))) for j in range(len(matrix_[0]))]


def norm(x):
    """RMSNorm with its gain at 1: the vector divided by the root of the mean of its squares."""
    rms = math.sqrt(sum(v * v for v in x) / len(x))
    return r2([v / rms for v in x])


def softmax(scores):
    powers = [math.exp(s) for s in scores]
    return [p / sum(powers) for p in powers]


def attention(normed, at):
    """Causal attention of the token at `at` over the tokens up to it: one head of 4 numbers."""
    q = times(normed[at], W_Q)
    keys = [times(n, W_K) for n in normed[: at + 1]]
    values = [times(n, W_V) for n in normed[: at + 1]]
    share = softmax([sum(a * b for a, b in zip(q, k)) / math.sqrt(D) for k in keys])
    mixed = [sum(share[i] * values[i][j] for i in range(len(values))) for j in range(D)]
    return r2(times(mixed, W_O)), share


def feed_forward(x):
    return r2(times([max(0.0, v) for v in times(x, W_1)], W_2))


AT = TOKENS.index("basil")
x = X["basil"]
n1 = norm(x)
a, share = attention([norm(X[t]) for t in TOKENS], AT)
m = r2([u + v for u, v in zip(x, a)])  # the middle vector, between the two parts
n2 = norm(m)
f = feed_forward(n2)
out = r2([u + v for u, v in zip(m, f)])

assert [round(s, 2) for s in share] == [0.26, 0.24, 0.50]
assert n1 == [0.7, 0.42, -1.54, 0.98] and a == [0.73, 0.58, 0.57, -0.69]
assert m == [1.23, 0.88, -0.53, 0.01] and f == [0.21, 0.29, 0.21, 0.17] and out == [1.44, 1.17, -0.32, 0.18]
assert abs(sum(v * v for v in n1) / D - 1) < 0.02  # the mean of the squares is 1 after the norm
assert round(math.sqrt(sum(v * v for v in x) / D), 2) == 0.71

STAGES = ["x", "norm x", "attn", "m = x+a", "norm m", "ffn", "out=m+f"]
VALUES = [x, n1, a, m, n2, f, out]
TOP = 2
assert max(abs(v) for row in VALUES for v in row) <= TOP


def picture(shown, now):
    """The stages of basil's vector, one row each; those not reached yet are hidden."""
    return matrix(
        grid(VALUES, "basil's vector", rows=STAGES, scale=(-TOP, TOP), key=True,
             hide=lambda i, j: i >= shown, now=[(now, j) for j in range(D)])
    )


step("basil's vector comes in: 4 numbers, x = (0.5, 0.3, −1.1, 0.7). Leafline's model has 2,048.", picture(1, 0))
step("**Normalise**: divide by the root of the mean of the squares, 0.71 here, so the squares average 1.", picture(2, 1))
step("**Attention** over frost, kills and basil (weights 0.26, 0.24, 0.50) gives an update a, from random weights not shown.", picture(3, 2))
step("**Add**: m = x + a. The update is added to x, so x itself goes on unchanged: 0.5 + 0.73 = 1.23.", picture(4, 3))
step("Normalise m, then the **feed-forward** layer, 4 → 16 → 4 numbers, works on basil alone: f.", picture(6, 5))
step("**Add** again: out = m + f = (1.44, 1.17, −0.32, 0.18), the input of the next block.", picture(7, 6))
