"""A 3 × 3 filter slides over a 5 × 5 patch of one of Pomwick's photos and writes one number at each
place: it finds where the brown of a bruise begins, to the right of the skin."""

from visuals import grid, matrix, step

# How brown each pixel is, from 0 (clean skin) to 9, in a 5 × 5 patch of a photo: skin on the left, a
# bruise on the right.
PATCH = [
    [1, 1, 1, 6, 7],
    [1, 1, 2, 7, 7],
    [1, 1, 1, 6, 7],
    [1, 1, 2, 7, 7],
    [1, 1, 1, 7, 7],
]
# Negative on the left, positive on the right: it adds up how much browner the right is than the left.
FILTER = [[-1, 0, 1] for _ in range(3)]
MOST = 27  # the numbers it can write run from −27 to 27, so every step shades them the same way


def slide(image, kernel):
    """The filter over every place where it fits: no padding, a step of 1."""
    k = len(kernel)
    return [
        [sum(image[i + a][j + b] * kernel[a][b] for a in range(k) for b in range(k)) for j in range(len(image[0]) - k + 1)]
        for i in range(len(image) - k + 1)
    ]


out = slide(PATCH, FILTER)
assert out == [[1, 16, 17], [2, 17, 16], [1, 17, 17]]

# What libraries call a convolution does not flip the filter: strictly it is a cross-correlation.
# Flipping this one turns it round, and every number changes its sign.
flipped = [row[::-1] for row in FILTER[::-1]]
assert slide(PATCH, flipped) == [[-v for v in row] for row in out]

# A shift of the patch is a shift of the output: a skin column on the left moves everything one
# cell to the right, and so does the output (for a step of 1, away from the edges).
wider = [[1] + row for row in PATCH]
shifted = slide(wider, FILTER)
assert [row[1:] for row in shifted[:3]] == out and len(shifted[0]) == 4


def picture(at, all_done=False):
    """The picture with the filter at `at`: the output holds what was written up to it."""
    window = None if at is None else (*at, 3, 3)
    shown = [[out[i][j] if all_done or (at is not None and (i, j) <= at) else None for j in range(3)] for i in range(3)]
    return matrix(
        grid(PATCH, "how brown", window=window, scale=(0, 9)),
        grid(FILTER, "filter", scale=(-1, 1), key=True),
        grid(shown, "output", scale=(-MOST, MOST), now=at, key=True),
        signs="∗=",
    )


step(
    "Nothing is written yet. The filter's nine numbers are −1, 0 and 1: the right minus the left.",
    picture(None),
)
for i in range(3):
    for j in range(3):
        step(
            f"At row {i + 1}, column {j + 1} the nine products add up to **{out[i][j]}**, and go to the output.",
            picture((i, j)),
        )
step(
    "The output is 16 or 17 where the skin meets the bruise, and 1 or 2 elsewhere: the filter found an edge.",
    picture(None, all_done=True),
)
