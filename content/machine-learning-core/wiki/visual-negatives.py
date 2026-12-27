"""One row of the contrastive loss for the shopper's photo of the Arlo oak chair, at τ = 0.1, with three kinds of
negatives: random products, other oak chairs, and the same chair sold by a second seller, wrongly counted as another."""

import math

from visuals import column, records, still

TAU = 0.1
RIGHT = 0.82  # the cosine of the photo with the Arlo chair's studio photo, as in visual-loss.py
BATCHES = [
    ("random", [0.10, 0.05, 0.02]),  # a lamp, a rug, a vase (made-up cosines)
    ("hard", [0.71, 0.66, 0.62]),  # the Bram, Oslo and Wren oak chairs
    ("one false", [0.86, 0.10, 0.05]),  # S-88310, the Arlo chair from a second seller, then a lamp and a rug
]


def row_loss(negatives):
    e = math.exp(RIGHT / TAU)
    return -math.log(e / (e + sum(math.exp(c / TAU) for c in negatives)))


LOSSES = [round(row_loss(n), 3) for _, n in BATCHES]
assert LOSSES == [0.002, 0.513, 0.913]
# Without the false negative, the same row (lamp and rug only) has a loss of 0.001: the 0.91 comes from pushing two
# photos of one chair apart.
assert round(row_loss([0.10, 0.05]), 3) == 0.001

still(
    "At τ = 0.1, random negatives give a loss of 0.002 and other oak chairs 0.51. A false one gives 0.91.",
    column(
        records(
            ["negatives", "cosines", "loss"],
            [[name, " ".join(f"{c:.2f}" for c in n), f"{l:.3f}" if l < 0.01 else f"{l:.2f}"] for (name, n), l in zip(BATCHES, LOSSES)],
            focus="loss",
            now=1,
        ),
        title="Arlo's photo, right one at 0.82",
        note="One false: S-88310 is the same chair from a second seller, counted as another product.",
    ),
)
