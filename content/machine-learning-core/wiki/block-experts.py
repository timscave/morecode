"""Mixture of experts: in each such layer, a router scores the 8 experts for each token, keeps the
2 best and shares the token between them; the other 6 are not used for it. The router's weights and
the tokens' vectors are drawn at random (seed 7): they show how routing works, not which expert a
trained model would pick. The counts are of an assumed Leafline model whose 24 feed-forward layers
each become 8 experts the size of one."""

import math
import random

from visuals import grid, matrix, step

TOKENS = ["Do", "slugs", "eat", "basil", "?"]
EXPERTS, KEEP, D = 8, 2, 4
rng = random.Random(7)
VECTORS = [[round(rng.gauss(0, 1), 1) for _ in range(D)] for _ in TOKENS]
ROUTER = [[round(rng.gauss(0, 1), 1) for _ in range(EXPERTS)] for _ in range(D)]


def softmax(scores):
    powers = [math.exp(s) for s in scores]
    return [p / sum(powers) for p in powers]


def route(x):
    """The router's scores for the 8 experts, the 2 highest, and their shares in whole percent."""
    scores = [sum(x[i] * ROUTER[i][e] for i in range(D)) for e in range(EXPERTS)]
    best = sorted(range(EXPERTS), key=lambda e: -scores[e])[:KEEP]
    kept = softmax([scores[e] for e in best])  # softmax over the 2 kept: the same as over all 8, then shared again
    first = round(100 * kept[0])
    shares = [0] * EXPERTS
    shares[best[0]], shares[best[1]] = first, 100 - first
    return shares, best


ROUTES = [route(x) for x in VECTORS]
SHARES = [shares for shares, _ in ROUTES]
assert all(sum(row) == 100 and sum(v > 0 for v in row) == KEEP for row in SHARES)

# Counted from Leafline's sizes, assumed: each layer's feed-forward 2,048 → 8,192 → 2,048 becomes 8.
VOCABULARY, WIDTH, LAYERS, FF = 32_000, 2_048, 24, 8_192
EMBEDDING, ATTENTION, EXPERT = VOCABULARY * WIDTH, 4 * WIDTH * WIDTH, 2 * WIDTH * FF
ROUTER_SIZE, NORMS = WIDTH * EXPERTS, 2 * WIDTH
TOTAL = EMBEDDING + LAYERS * (ATTENTION + EXPERTS * EXPERT + ROUTER_SIZE + NORMS) + WIDTH
ACTIVE = EMBEDDING + LAYERS * (ATTENTION + KEEP * EXPERT + ROUTER_SIZE + NORMS) + WIDTH
assert (round(TOTAL / 1e9, 2), round(ACTIVE / 1e9, 2), round(ACTIVE / TOTAL, 2)) == (6.91, 2.08, 0.30)
assert round(2 * TOTAL / 1e9, 1) == 13.8  # gigabytes at 16 bits: every expert is kept in memory


def names(row):
    best = [e + 1 for e in sorted(range(EXPERTS), key=lambda e: -row[e])[:KEEP]]
    return f"{best[0]} ({row[best[0] - 1]}%) and {best[1]} ({row[best[1] - 1]}%)"


def picture(shown, active=False):
    """The shares of the tokens routed so far; a 0 is an expert that does nothing for that token."""
    now = [(shown - 1, e) for e in ROUTES[shown - 1][1]]
    if active:  # every share that does work: 2 experts for each token
        now = [(t, e) for t, (_, best) in enumerate(ROUTES) for e in best]
    return matrix(
        grid(SHARES, "share, %", rows=TOKENS, cols=[str(e + 1) for e in range(EXPERTS)], scale=(0, 100), digits=0,
             hide=lambda i, j: i >= shown, now=now)
    )


step(f"In one layer the router scores 8 experts for “Do” and keeps 2: experts {names(SHARES[0])}.", picture(1))
step(f"“slugs” goes to experts {names(SHARES[1])}. Each token is routed on its own.", picture(2))
step(f"“basil” goes to {names(SHARES[3])}. 6 of the 8 experts are not used for this token and add nothing to it.", picture(4))
step("All 5 tokens are routed. The next layer has a router of its own and picks again for each token.", picture(5))
step("Marked: the 10 shares that do work. With 8 experts in each of 24 layers, 6.91 billion parameters, of which 2.08 billion (30%) work for a token.", picture(5, active=True))
