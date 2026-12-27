"""Which numbers are averaged: batch normalisation takes a neuron's numbers over the batch (a column), layer normalisation
all the numbers of one apple (a row), and a batch-norm layer that predicts uses numbers stored from earlier batches.
The activations are made up: 4 apples, a layer of 3 neurons. ε, which keeps a division safe, and the learned scale and
shift are left out of the numbers."""

import math

from visuals import grid, matrix, step

APPLES = ["118", "205", "311", "427"]
NEURONS = ["h₁", "h₂", "h₃"]
H = [[2, 5, 5], [4, 3, 1], [4, 3, 3], [6, 1, 3]]
STORED_MEAN, STORED_VAR = [4.2, 2.9, 3.1], [2.1, 2.3, 1.8]  # made up: what earlier batches left in the running averages


def mean(v):
    return sum(v) / len(v)


def var(v):
    """The variance used to normalise: the mean square distance from the mean (divided by the count)."""
    m = mean(v)
    return sum((x - m) ** 2 for x in v) / len(v)


def normal(x, m, v):
    return (x - m) / math.sqrt(v)


columns = [[H[i][j] for i in range(4)] for j in range(3)]
by_batch = [[normal(H[i][j], mean(columns[j]), var(columns[j])) for j in range(3)] for i in range(4)]
by_apple = [[normal(H[i][j], mean(H[i]), var(H[i])) for j in range(3)] for i in range(4)]
stored = [[normal(H[i][j], STORED_MEAN[j], STORED_VAR[j]) for j in range(3)] for i in range(4)]

assert [(mean(c), var(c)) for c in columns] == [(4, 2), (3, 2), (3, 2)]
assert [round(by_batch[i][0], 2) for i in range(4)] == [-1.41, 0.0, 0.0, 1.41]  # (2 − 4) / √2 and (6 − 4) / √2
assert (mean(H[0]), var(H[0])) == (4, 2) and [round(v, 2) for v in by_apple[0]] == [-1.41, 0.71, 0.71]
assert [round(by_batch[i][j], 2) for i in range(4) for j in range(3)][:3] == [-1.41, 1.41, 1.41]
assert [round(v, 2) for v in stored[0]] == [-1.52, 1.38, 1.42]  # (2 − 4.2) / √2.1, (5 − 2.9) / √2.3, (5 − 3.1) / √1.8
# A batch norm layer that predicts gives an apple the same numbers whatever else is in the batch; layer norm too.
other = [[7, 0, 9]] + H[1:]
assert [normal(other[0][j], STORED_MEAN[j], STORED_VAR[j]) for j in range(3)] != stored[0] and stored[1] == [normal(H[1][j], STORED_MEAN[j], STORED_VAR[j]) for j in range(3)]
# In training the numbers of apple 205 depend on the other three: change apple 118 and its column's numbers change.
col0 = [other[i][0] for i in range(4)]
assert normal(4, mean(col0), var(col0)) != by_batch[1][0]

BEFORE, AFTER = (0, 6), (-1.6, 1.6)  # the shade scale of each grid, the same in every step


def picture(out, show, window=None, now=None):
    return matrix(
        grid(H, "layer output", rows=APPLES, cols=NEURONS, scale=BEFORE, digits=0, window=window),
        grid(out, "normalised", rows=APPLES, cols=NEURONS, scale=AFTER, hide=lambda i, j: not show(i, j), key=True, now=now),
        signs="→",
    )


nothing = lambda i, j: False  # noqa: E731
step("The output of a layer of 3 neurons for a batch of 4 apples. Normalising it makes each number its distance from a mean, in spreads.", picture(by_batch, nothing))
step(
    "**Batch normalisation**, training: h₁'s four numbers 2, 4, 4, 6 have mean 4 and variance 2, so 2 becomes (2 − 4) / √2 = −1.41.",
    picture(by_batch, lambda i, j: j == 0, window=(0, 0, 4, 1)),
)
step("Each neuron by itself, over the batch: a column. Each column of the result has mean 0.", picture(by_batch, lambda i, j: True, window=(0, 1, 4, 1)))
step(
    "**Layer normalisation**: apple 118's three numbers 2, 5, 5 have mean 4 and variance 2: −1.41, 0.71, 0.71. A row, with no other apple.",
    picture(by_apple, lambda i, j: i == 0, window=(0, 0, 1, 3)),
)
step(
    "Batch normalisation, predicting: stored means 4.2, 2.9, 3.1 and variances 2.1, 2.3, 1.8 from earlier batches. Apple 118: −1.52, 1.38, 1.42.",
    picture(stored, lambda i, j: i == 0, window=(0, 0, 1, 3)),
)
