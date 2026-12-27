"""Queries times keys for three tokens: each score is one query times one key, number by number,
added up. The queries and keys are made up and small; in a model each comes from the token's vector
times a matrix learned in training."""

from visuals import grid, matrix, step

TOKENS = ["frost", "kills", "basil"]
# Made up, 4 numbers each (dₖ = 4). The same in attn-formula and attn-positions.
Q = [[1, -1, 1, 0], [-1, 1, -1, 1], [0, 0, 1, -1]]
K = [[-1, 1, 2, 2], [1, 0, 2, 2], [0, 2, 1, -1]]
KT = [list(col) for col in zip(*K)]  # one key in each column
S = [[sum(a * b for a, b in zip(q, k)) for k in K] for q in Q]
assert S == [[0, 3, -1], [2, -1, 0], [0, 0, 2]]
KILLS, FROST = 1, 0
assert [a * b for a, b in zip(Q[KILLS], K[FROST])] == [1, 1, -2, 2]


def picture(filled, row=None, col=None):
    """`filled` is the set of scores worked out; the window is the query and the key of the step."""
    return matrix(
        grid(Q, "Q", rows=TOKENS, scale=(-2, 2), digits=0, window=None if row is None else (row, 0, 1, 4)),
        grid(KT, "Kᵀ", cols=TOKENS, scale=(-2, 2), digits=0, window=None if col is None else (0, col, 4, 1)),
        grid(S, "scores", rows=TOKENS, cols=TOKENS, scale=(-3, 3), digits=0, hide=lambda i, j: (i, j) not in filled,
             now=None if row is None or col is None else (row, col)),
        signs="×=",
    )


ALL = {(i, j) for i in range(3) for j in range(3)}
step("Made-up queries Q and keys K of 4 numbers for frost, kills and basil. Kᵀ has one key in each column.", picture(set()))
step(
    "The query of kills times the key of frost: (−1)(−1) + 1 × 1 + (−1) × 2 + 1 × 2 = **2**.",
    picture({(KILLS, FROST)}, KILLS, FROST),
)
step("The query of kills against each key: 2 for frost, −1 for kills itself, 0 for basil.", picture({(KILLS, j) for j in range(3)}, KILLS, 2))
step("Every query against every key: 9 scores, one for each pair. Q × Kᵀ does them all at once.", picture(ALL))
