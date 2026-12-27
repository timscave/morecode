"""The size of what a filter writes: a filter slid over Pomwick's 64 × 64 photo, with padding and with a
step, counted place by place and checked against the formula."""

from visuals import column, records, still

N = 64  # pixels along a side of the photo


def places(n, k, padding, stride):
    """How many places a k-wide filter reaches along a side: slide it, and count."""
    padded = n + 2 * padding
    count, start = 0, 0
    while start + k <= padded:
        count += 1
        start += stride
    return count


def formula(n, k, padding, stride):
    return (n + 2 * padding - k) // stride + 1


def table(k, cases):
    rows = []
    for padding, stride in cases:
        side = places(N, k, padding, stride)
        assert side == formula(N, k, padding, stride)
        rows.append([padding, stride, f"{side} × {side}"])
    return rows


three = table(3, [(0, 1), (1, 1), (0, 2), (1, 2)])
five = table(5, [(0, 1), (2, 1), (0, 2), (2, 2)])
assert [r[2] for r in three] == ["62 × 62", "64 × 64", "31 × 31", "32 × 32"]
assert [r[2] for r in five] == ["60 × 60", "64 × 64", "30 × 30", "32 × 32"]
# The padding that keeps the size with a step of 1 is (k − 1) / 2, for a k that is odd.
assert formula(N, 3, 1, 1) == N and formula(N, 5, 2, 1) == N
# With 64 pixels, a 3-wide filter and a step of 2 and no padding, the last column is never under it:
# the places start at 0, 2, … 60 and the last covers the 61st to the 63rd pixel.
assert places(N, 3, 0, 2) == 31 and 2 * (31 - 1) + 3 == 63

cols = ["padding", "step", "output"]
still(
    "On a 64 × 64 photo, padding of 1 keeps the size and a step of 2 halves it, for a filter of 3 × 3. "
    "A 5 × 5 filter needs a padding of 2.",
    column(records(cols, three, focus="output", now=1), title="a 3 × 3 filter"),
    column(records(cols, five, focus="output", now=1), title="a 5 × 5 filter"),
)
