"""The causal mask: a model that writes text one token after another may not look at the tokens
that come after the one it is working on. The scores are made up, to show the steps."""

import math

from visuals import grid, matrix, step

TOKENS = ["frost", "hit", "basil", "so", "cover", "it"]
# Made up. Row: the token that asks; column: the token that answers. The last row is that of attn-it.
SCORES = [
    [3, 0, 1, -1, 0, 0],
    [2, 1, 2, -1, 0, 0],
    [1, 1, 2, -1, 1, 0],
    [0, 2, 0, 2, 1, 0],
    [1, 0, 2, 0, 2, 1],
    [1, 0, 3, -1, 0, 0],
]
N = len(TOKENS)


def softmax(scores):
    powers = [math.exp(s) for s in scores]
    return [p / sum(powers) for p in powers]


def later(i, j):
    return j > i


full = [softmax(row) for row in SCORES]
masked = [softmax(row[: i + 1]) + [0] * (N - i - 1) for i, row in enumerate(SCORES)]
# Every printed row adds up to 1, with and without the mask.
for rows, upto in ((full, lambda i: N), (masked, lambda i: i + 1)):
    for i, row in enumerate(rows):
        assert abs(sum(round(w, 2) for w in row[: upto(i)]) - 1) < 1e-9
assert [round(w, 2) for w in masked[-1]] == [round(w, 2) for w in full[-1]] == [0.10, 0.04, 0.77, 0.01, 0.04, 0.04]
assert masked[0][0] == 1 and [round(w, 2) for w in masked[2][:3]] == [0.21, 0.21, 0.58]
left = sum(full[2][:3])
assert [round(w, 2) for w in full[2][:3]] == [0.16, 0.16, 0.44] and round(left, 2) == 0.76


def picture(rows, hide=None, now=None):
    return matrix(grid(rows, "weights", rows=TOKENS, cols=TOKENS, scale=(0, 1), hide=hide, now=now, key=True))


step("Full attention, as in an encoder like BERT: each row is one token's weights over all 6, adding up to 1.", picture(full))
step(
    "The **mask** hides the tokens after each one. Left in the row of basil: 0.16 + 0.16 + 0.44 = 0.76.",
    picture(full, hide=later, now=[(2, j) for j in range(3)]),
)
step("Softmax again over what is left, so each row adds up to 1: basil now gives itself 0.58.", picture(masked, hide=later, now=[(2, j) for j in range(3)]))
step(
    "frost, first, can look only at itself: 1. it, last, sees every token, as without the mask: 0.77 for basil.",
    picture(masked, hide=later, now=[(0, 0), (5, 2)]),
)
