"""Several heads of attention over the same tokens, each with its own queries and keys, so each looks
for something else. The weights are made up from a rule each, to show the idea; heads of trained
models show such patterns, among others."""

import math

from visuals import column, grid, matrix, still

TOKENS = ["frost", "hit", "basil", "so", "cover", "it"]
NOUNS = {0, 2}  # frost and basil
N = len(TOKENS)


def softmax(scores):
    powers = [math.exp(s) for s in scores]
    return [p / sum(powers) for p in powers]


def head(score):
    """Each row's weights over the tokens up to it, from a made-up score for each pair."""
    return [softmax([score(i, j) for j in range(i + 1)]) + [0] * (N - i - 1) for i in range(N)]


RULES = {
    "the token before": lambda i, j: 4 if j == i - 1 else 0,
    "frost and basil": lambda i, j: 4 if j in NOUNS else 0,
    "all alike": lambda i, j: 0,
}
heads = {name: head(rule) for name, rule in RULES.items()}
before, nouns, alike = heads.values()
assert all(row.index(max(row)) == i - 1 for i, row in enumerate(before) if i > 0)
assert nouns[5].index(max(nouns[5])) in NOUNS and round(alike[5][0], 2) == 0.17  # 1 / 6

still(
    "Three made-up heads over the same 6 tokens, with the mask: the largest weight of each row is on the token before, on frost or basil, or nowhere.",
    *[
        column(matrix(grid(w, f"head {n}", rows=TOKENS, cols=TOKENS, scale=(0, 1), hide=lambda i, j: j > i, numbers=False)), title=name)
        for n, (name, w) in enumerate(heads.items(), 1)
    ],
)
