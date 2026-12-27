"""Recall against speed, measured: an IVF index of 4,000 made-up vectors of 8 numbers in 40 lists,
and 100 questions that are not in it. Speed is counted as distances computed for a question, and
recall@10 is the share of the exact 10 nearest that the index returns."""

import math
import random

from visuals import column, line, plot, point, records, still

rng = random.Random(5)
SIZE, LISTS = 8, 40
MIDDLES = [[rng.gauss(0, 1) for _ in range(SIZE)] for _ in range(100)]


def draw():
    middle = rng.choice(MIDDLES)
    return tuple(x + rng.gauss(0, 0.6) for x in middle)


VECTORS = [draw() for _ in range(4000)]
QUESTIONS = [draw() for _ in range(100)]


def nearest(q, ids, k=10):
    return sorted(ids, key=lambda i: math.dist(q, VECTORS[i]))[:k]


# k-means for the lists, 8 rounds from 40 vectors picked at random
centers = rng.sample(VECTORS, LISTS)
for _ in range(8):
    owner = [min(range(LISTS), key=lambda c: math.dist(v, centers[c])) for v in VECTORS]
    mine = [[v for v, o in zip(VECTORS, owner) if o == c] for c in range(LISTS)]
    centers = [tuple(sum(col) / len(m) for col in zip(*m)) if m else centers[c] for c, m in enumerate(mine)]
owner = [min(range(LISTS), key=lambda c: math.dist(v, centers[c])) for v in VECTORS]
members = [[i for i, o in enumerate(owner) if o == c] for c in range(LISTS)]

truth = [set(nearest(q, range(len(VECTORS)))) for q in QUESTIONS]


def ivf(probes):
    """Mean distances computed for a question, and mean recall@10 against exact search."""
    cost = found = 0
    for q, exact in zip(QUESTIONS, truth):
        lists = sorted(range(LISTS), key=lambda c: math.dist(q, centers[c]))[:probes]
        ids = [i for c in lists for i in members[c]]
        cost += LISTS + len(ids)
        found += len(set(nearest(q, ids)) & exact) / 10
    return cost / len(QUESTIONS), found / len(QUESTIONS)


PROBES = [1, 2, 3, 4, 6, 8, 12]
curve = {p: ivf(p) for p in PROBES}
one, four = curve[1], curve[4]
assert (round(one[0]), round(one[1], 2)) == (161, 0.68)
assert (round(four[0]), round(four[1], 2)) == (487, 0.94)
assert (round(curve[12][0]), round(curve[12][1], 3)) == (1335, 0.999) and ivf(LISTS) == (4040, 1)  # every list: as exact, plus the centers

still(
    "Measured on 4,000 made-up vectors: 1 probe computes 161 distances a question and finds 68% of the exact 10 nearest; 4 probes, 487 and 94%; exact search, 4,000 and all.",
    column(
        plot(
            ("distances a question", 0, 4000),
            ("recall@10 vs exact", 0, 1),
            points=[point(*one, label="1 probe", mark="now"), point(*four, label="4 probes", mark="now"), point(4000, 1, label="exact")],
            lines=[line([curve[p] for p in PROBES])],
        ),
        title="IVF, 40 lists",
    ),
    column(
        records(
            ["search", "distances", "recall@10"],
            [["1 probe", f"{one[0]:.0f}", f"{one[1]:.2f}"], ["4 probes", f"{four[0]:.0f}", f"{four[1]:.2f}"], ["exact", "4,000", "1.00"]],
            focus="recall@10",
        ),
        title="100 questions",
    ),
)
