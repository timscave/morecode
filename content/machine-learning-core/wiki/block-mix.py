"""What each half of a block reads: in attention a token's output depends on the tokens up to it,
in the feed-forward layer only on the token itself. The same small block as `block-pass`. The block is small (vectors of d = 4 numbers, one head, a feed-forward layer
4 → 16 → 4) and its weights are drawn at random with a fixed seed, so the numbers are real sums of
an untrained block: they show the steps, not what a trained model would write. Each stage is
rounded to 2 decimals before the next, so the sums drawn add up."""

import math
import random

from visuals import column, grid, matrix, still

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



normed = [norm(X[t]) for t in TOKENS]
N = len(TOKENS)


def attention_outputs(vectors):
    return [attention(vectors, at)[0] for at in range(N)]


def ffn_outputs(vectors):
    return [feed_forward(v) for v in vectors]


def reads(layer):
    """1 where the output of a row's token changes when the column's token is nudged, else 0."""
    before = layer(normed)
    found = [[0] * N for _ in range(N)]
    for j in range(N):
        nudged = [[v + 0.5 for v in vec] if k == j else vec for k, vec in enumerate(normed)]
        after = layer(nudged)
        for i in range(N):
            found[i][j] = int(after[i] != before[i])
    return found


SHARES = [[round(s, 2) for s in attention(normed, at)[1]] + [None] * (N - at - 1) for at in range(N)]
ATTENTION, FFN = reads(attention_outputs), reads(ffn_outputs)
assert ATTENTION == [[1, 0, 0], [1, 1, 0], [1, 1, 1]]  # the tokens up to each one: the causal mask
assert FFN == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]  # each token alone
assert SHARES[2] == [0.26, 0.24, 0.5] and all(abs(sum(s for s in row if s is not None) - 1) < 0.015 for row in SHARES)

still(
    "Attention: basil's output takes 0.26 of frost, 0.24 of kills and 0.50 of itself. Feed-forward: each output reads only its own token (1), never another (0).",
    column(
        matrix(grid(SHARES, "weights", rows=TOKENS, cols=TOKENS, scale=(0, 1))),
        title="Attention",
        note="moves things between tokens",
    ),
    column(
        matrix(grid(FFN, "reads the token", rows=TOKENS, cols=TOKENS, scale=(0, 1), digits=0)),
        title="Feed-forward",
        note="works on each token alone",
    ),
)
