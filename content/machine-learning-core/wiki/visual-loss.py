"""The contrastive loss on a batch of 4 pairs at Settlewood: each shopper's photo should be nearest the studio photo
of its own product. Its cosines are divided by the temperature, made chances by a softmax along the row, and the
loss is minus the log of the chance on the right one."""

import math

from visuals import grid, matrix, step

ROWS = ["Arlo", "lamp", "rug", "Bram"]  # the shoppers' photos: the Arlo oak chair, a lamp, a rug, the Bram oak chair
COLS = ["Arlo", "lamp", "rug", "Bram"]  # the studio photos of the same four products
# Made-up cosines between the vectors of each shopper's photo and each studio photo. The two oak chairs look alike.
COSINE = [
    [0.82, 0.10, 0.05, 0.71],
    [0.12, 0.76, 0.20, 0.08],
    [0.03, 0.15, 0.68, 0.10],
    [0.69, 0.05, 0.12, 0.79],
]


def chances(tau):
    """A softmax along each row of cosine ÷ τ."""
    out = []
    for row in COSINE:
        e = [math.exp(c / tau) for c in row]
        out.append([round(x / sum(e), 2) for x in e])
    return out


def loss(tau):
    """Minus the log of the chance on the right partner, the diagonal, for each row, and their mean."""
    each = []
    for i, row in enumerate(COSINE):
        e = [math.exp(c / tau) for c in row]
        each.append(-math.log(e[i] / sum(e)))
    return [round(x, 2) for x in each], round(sum(each) / len(each), 2)


WARM, COLD = 1.0, 0.1
assert loss(WARM) == ([1.05, 0.96, 0.98, 1.06], 1.01)
assert loss(COLD) == ([0.29, 0.01, 0.01, 0.31], 0.15)
assert chances(WARM)[0] == [0.35, 0.17, 0.16, 0.31] and chances(COLD)[0] == [0.75, 0.0, 0.0, 0.25]
assert chances(COLD)[3] == [0.27, 0.0, 0.0, 0.73]
DIAGONAL = [(i, i) for i in range(4)]


def picture(right=None, now=None, shown=None):
    hidden = [[None] * 4 for _ in range(4)]
    return matrix(
        grid(COSINE, "cosine", rows=ROWS, cols=COLS, scale=(0, 1), key=True, now=now),
        grid(shown or hidden, "chance", rows=ROWS, cols=COLS, scale=(0, 1), key=True, done=right, now=now if shown else None),
        signs="→",
    )


step("4 shoppers' photos (rows) and the studio photos of their products (columns): their cosines.", picture(now=DIAGONAL))
step("At τ = 1, each row's softmax is nearly flat: 0.35 on Arlo's own photo. The mean loss is 1.01.", picture(right=DIAGONAL, shown=chances(WARM)))
step("At τ = 0.1, Arlo gets 0.75 and the lamp and the rug 0.99: the mean loss falls to 0.15.", picture(right=DIAGONAL, shown=chances(COLD)))
step("What is left is the two oak chairs: Bram takes 0.25 of Arlo's row. Training pushes them apart.", picture(right=DIAGONAL, now=[(0, 3), (3, 0)], shown=chances(COLD)))
