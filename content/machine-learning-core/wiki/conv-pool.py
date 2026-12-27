"""Max pooling: the strongest number of each 2 × 2 block of an edge detector's output, so a 6 × 6 map
becomes 3 × 3; then the strongest edge moves by one cell, once inside its block and once out of it."""

from visuals import grid, matrix, step

# How strongly an edge detector fired at each place of a 6 × 6 patch, from 0 to 9.
MAP = [
    [0, 1, 0, 0, 2, 0],
    [1, 9, 1, 0, 0, 1],
    [0, 2, 0, 6, 0, 0],
    [0, 1, 1, 0, 7, 0],
    [3, 0, 0, 1, 0, 0],
    [0, 0, 2, 0, 0, 5],
]


def pool(m, size=2):
    """The largest number of each block of size × size, blocks side by side with no overlap."""
    n = len(m) // size
    return [[max(m[size * i + a][size * j + b] for a in range(size) for b in range(size)) for j in range(n)] for i in range(n)]


out = pool(MAP)
assert out == [[9, 1, 2], [2, 6, 7], [3, 2, 5]]


def moved(m, at, to):
    """The same map with the number at `at` put at `to`, where the number that was there goes to `at`."""
    m = [row[:] for row in m]
    (a, b), (c, d) = at, to
    m[a][b], m[c][d] = m[c][d], m[a][b]
    return m


# The 9 one cell to the left stays in its block: the pooled map is the same. One cell to the right it
# is in the next block, and the pooled map changes.
left = moved(MAP, (1, 1), (1, 0))
right = moved(MAP, (1, 1), (1, 2))
assert pool(left) == out
assert pool(right) != out and pool(right)[0] == [1, 9, 2]


def picture(m, at, written):
    """The map `m` with its block `at` framed, and the pooled cells written up to `at` ('all' for every one)."""
    window = None if at is None else (2 * at[0], 2 * at[1], 2, 2)
    shown = [
        [pool(m)[i][j] if written == "all" or (written is not None and (i, j) <= written) else None for j in range(3)]
        for i in range(3)
    ]
    return matrix(
        grid(m, "edge strength", window=window, scale=(0, 9)),
        grid(shown, "pooled", scale=(0, 9), now=at if at is not None and written != "all" else None),
        signs="→",
    )


step("The detector's output on a 6 × 6 patch. Max pooling takes the strongest number of each 2 × 2 block.", picture(MAP, None, None))
for i in range(3):
    for j in range(3):
        block = [MAP[2 * i + a][2 * j + b] for a in range(2) for b in range(2)]
        step(
            f"Block {i + 1}, {j + 1} holds {', '.join(map(str, block))}: the strongest is **{max(block)}**.",
            picture(MAP, (i, j), (i, j)),
        )
step(
            "Pooled: 3 × 3, half as wide. Now the 9 moves one cell left, inside its block: the pooled map is the same.",
            picture(left, None, "all"),
)
step(
            "One cell right instead, it is in the next block: the pooled map changes, and its first row is now 1, 9, 2.",
            picture(right, None, "all"),
)
