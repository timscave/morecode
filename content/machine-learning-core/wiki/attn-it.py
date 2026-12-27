"""How `it` finds what it stands for: its query is compared with the key of each token up to it,
the scores become weights by softmax, and the weights say how much of each token's value it takes.
The scores are made up, to show the steps; a trained model learns its own."""

import math

from visuals import grid, matrix, step

TOKENS = ["frost", "hit", "basil", "so", "cover", "it"]
SCORES = [1, 0, 3, -1, 0, 0]  # the query of `it` against each key, made up


def softmax(scores):
    powers = [math.exp(s) for s in scores]
    return [p / sum(powers) for p in powers]


weights = softmax(SCORES)
shown = [round(w, 2) for w in weights]
assert shown == [0.10, 0.04, 0.77, 0.01, 0.04, 0.04] and abs(sum(shown) - 1) < 1e-9
BASIL = TOKENS.index("basil")


def picture(scored, weighed, now=None):
    """The row of `it`: its scores, then its weights; what is not worked out yet is hidden."""
    return matrix(
        grid([SCORES], "scores", rows=["it"], cols=TOKENS, scale=(-1, 3), digits=0, hide=lambda i, j: not scored, now=now),
        grid([shown], "weights", rows=["it"], cols=TOKENS, scale=(0, 1), hide=lambda i, j: not weighed, now=now),
        signs="→",
    )


step("In “frost hit basil so cover it”, “it” sends a query, and each token up to it answers with its key.", picture(False, False))
step("The query times each key gives a score: 3 for basil, 1 for frost, −1 for so. Made-up numbers.", picture(True, False))
step("Softmax turns the scores into weights that add up to 1: **0.77 for basil**, 0.10 for frost.", picture(True, True))
step(
    "The new vector of “it” is 0.77 of basil's value, 0.10 of frost's, and a little of the rest: it now carries basil.",
    picture(True, True, now=(0, BASIL)),
)
