"""What each convolution layer of a stack sees. The sizes are worked out: the pixels of the photo that
one neuron of a layer depends on, found by raising each pixel of a row, through real layers. The
patterns are a drawing of what such layers tend to respond to in trained networks, not Pomwick's."""

import random

from visuals import grid, matrix, step

# Pomwick's photo is 64 pixels wide. The layers: a 3-wide convolution with padding 1, pooling over 2,
# a convolution again, pooling again, and a third convolution.
LAYERS = [("conv", 3), ("pool", 2), ("conv", 3), ("pool", 2), ("conv", 3)]
N = 64


def forward(row, kept, weights):
    """One row of the photo through the first layers: a 3-wide convolution with padding 1, or the
    strongest of every 2."""
    for (kind, size), w in zip(kept, weights):
        if kind == "conv":
            padded = [0.0] + row + [0.0]
            row = [sum(w[a] * padded[i + a] for a in range(size)) for i in range(len(row))]
        else:
            row = [max(row[i], row[i + 1]) for i in range(0, len(row), 2)]
    return row


rng = random.Random(1)
weights = [[rng.uniform(0.5, 1.5) for _ in range(3)] for _ in LAYERS]
base = [rng.uniform(0, 1) for _ in range(N)]


def reach(count):
    """How many pixels of the row the middle neuron of the first `count` layers depends on: the ones
    that change it when they are raised, by enough that a pooling cannot ignore them."""
    kept = LAYERS[:count]
    start = forward(base, kept, weights)
    spot = len(start) // 2
    changed = 0
    for p in range(N):
        nudged = base[:]
        nudged[p] += 100.0
        if forward(nudged, kept, weights)[spot] != start[spot]:
            changed += 1
    return changed


seen = [reach(n) for n in (1, 2, 3, 4, 5)]
# After each layer: 3 pixels, 4, 8, 10 and 18.
assert seen == [3, 4, 8, 10, 18]
FIRST, SECOND, THIRD = seen[0], seen[2], seen[4]
assert 18 / 64 == 0.28125

# A drawing, 4 × 4, of what the neurons of each layer tend to respond to: an edge, a corner, a spot.
EDGE = [[1, 1, 0, 0] for _ in range(4)]
CORNER = [[0, 0, 0, 0], [0, 1, 1, 1], [0, 1, 0, 0], [0, 1, 0, 0]]
SPOT = [[0, 0.5, 0.5, 0], [0.5, 1, 1, 0.5], [0.5, 1, 1, 0.5], [0, 0.5, 0.5, 0]]
TITLES = (f"conv 1: {FIRST} px", f"conv 2: {SECOND} px", f"conv 3: {THIRD} px")
HIDDEN = [[None] * 4 for _ in range(4)]


def picture(shown):
    patterns = [EDGE, CORNER, SPOT]
    return matrix(
        *(grid(patterns[k] if k < shown else HIDDEN, TITLES[k], scale=(0, 1), numbers=False) for k in range(3)),
        signs="→→",
    )


step(
    f"Each neuron of the first convolution sees {FIRST} × {FIRST} pixels of the 64 × 64 photo. A drawing, not to scale: such a layer tends to find edges.",
    picture(1),
)
step(
    f"After pooling and a second convolution, {SECOND} × {SECOND} pixels. A drawing, not to scale: edges combine into corners and curves.",
    picture(2),
)
step(
    f"A third sees {THIRD} × {THIRD}, a bit over a quarter of the width. A drawing, not to scale: parts such as a bruise or a stem.",
    picture(3),
)
