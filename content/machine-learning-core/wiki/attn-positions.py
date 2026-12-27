"""Why order has to be added. Without positions, full attention gives a token the same output
whatever the order of the others. Rotary positions turn a query and a key by an angle for each
place, so their score depends only on how far apart they are."""

import math

from visuals import column, line, plot, records, still

Q = {"frost": [1, -1, 1, 0], "kills": [-1, 1, -1, 1], "basil": [0, 0, 1, -1]}  # as in attn-qkv
K = {"frost": [-1, 1, 2, 2], "kills": [1, 0, 2, 2], "basil": [0, 2, 1, -1]}
V = {"frost": [1, 0], "kills": [1, 0], "basil": [2, 1]}


def softmax(scores):
    powers = [math.exp(s) for s in scores]
    return [p / sum(powers) for p in powers]


def output(word, sentence):
    """Full attention, with no positions: the output of `word` in a sentence."""
    weights = softmax([sum(a * b for a, b in zip(Q[word], K[other])) / 2 for other in sentence])
    return [sum(w * V[other][j] for w, other in zip(weights, sentence)) for j in range(2)]


A, B = ["frost", "kills", "basil"], ["basil", "kills", "frost"]
same = [round(x, 2) for x in output("kills", A)]
assert same == [round(x, 2) for x in output("kills", B)] == [1.23, 0.23]  # as in attn-formula


def written(v):
    return ", ".join(f"{x:.2f}" for x in v)


# Rotary: one pair of numbers of a query and a key, each turned by 25° for each place. Made up, so that
# the four arrows stand apart.
STEP = math.radians(25)
q, k = (0.8, -0.14), (1.0, 0.0)


def turned(v, place):
    c, s = math.cos(place * STEP), math.sin(place * STEP)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def score(a, b):
    return a[0] * b[0] + a[1] * b[1]


near = score(turned(q, 3), turned(k, 1))
far = score(turned(q, 6), turned(k, 4))
assert abs(near - far) < 1e-12 and round(near, 2) == 0.62  # two places apart, wherever they are
assert abs(score(turned(q, 3), turned(k, 0)) - near) > 0.1  # three apart is another score


def arrow(v, name, mark=None):
    return line([(0, 0), v], name=name, arrow=True, mark=mark)


still(
    f"Without positions, kills gets {written(same)} in both orders. Turned 25° a place, q at 3 and k at 1 score {near:.2f}, as do q at 6 and k at 4.",
    column(
        records(["text", "output of kills"], [[" ".join(A), written(same)], [" ".join(B), written(same)]], focus="output of kills"),
        title="No positions",
        note="Full attention, with the queries, keys and values above.",
    ),
    column(
        plot(
            ("1st number", -1.2, 1.2),
            ("2nd number", -1.2, 1.2),
            lines=[
                arrow(turned(q, 3), "q at 3", "now"),
                arrow(turned(k, 1), "k at 1", "now"),
                arrow(turned(q, 6), "q at 6"),
                arrow(turned(k, 4), "k at 4"),
            ],
            equal=True,
        ),
        title="Rotary positions, made-up q and k",
    ),
)
