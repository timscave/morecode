"""A loss that won't go down: what to check, in order, and what the first loss of the grading network should be."""

import math

from visuals import column, records, still

SHARES = (0.6, 0.3, 0.1)  # export, shop, juice
guess_thirds = -math.log(1 / 3)
guess_shares = -sum(p * math.log(p) for p in SHARES)  # the mean log loss of always saying 0.6, 0.3, 0.1 on apples graded in those shares
assert (round(guess_thirds, 3), round(guess_shares, 3)) == (1.099, 0.898)
assert guess_shares < guess_thirds and abs(math.log(3) - guess_thirds) < 1e-12

still(
    "A training loss that won't go down: check these in order. The first loss tells whether the start is sane: "
    "1.10 if every grade gets a third, 0.90 if it knows the shares.",
    column(
        records(
            ["#", "check"],
            [
                ["1", "the data, and the labels"],
                ["2", "the first loss"],
                ["3", "one small batch: to 0"],
                ["4", "η, up and down by 10"],
                ["5", "gradients: 0, NaN, huge"],
                ["6", "then size, steps, less dropout"],
            ],
            now=1,
        ),
        title="In this order",
    ),
    column(
        records(
            ["3 grades, first loss", "value"],
            [
                ["a third each", "1.10"],
                ["6, 3, 1 in 10", "0.90"],
            ],
            focus="value",
        ),
        title="What the first loss is",
        note="log loss, natural log, on apples graded 6, 3 and 1 in 10",
    ),
)
