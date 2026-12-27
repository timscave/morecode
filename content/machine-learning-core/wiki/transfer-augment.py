"""Augmentation on a 6 × 6 patch of an apple photo, red pixels as 1: mirroring keeps the red share and
so the grade; turning the colours changes it, and the label no longer fits."""

from visuals import column, grid, matrix, still

PATCH = [
    [1, 1, 1, 0, 0, 0],
    [1, 1, 1, 1, 0, 0],
    [1, 1, 1, 1, 1, 0],
    [1, 1, 1, 1, 1, 1],
    [0, 1, 1, 1, 1, 1],
    [0, 0, 0, 1, 0, 0],
]
EXPORT_FROM = 0.6  # assumed: export grade needs at least this share of red


def red(p):
    return sum(map(sum, p))


def grade(p):
    return "export" if red(p) / 36 >= EXPORT_FROM else "shop"


mirrored = [row[::-1] for row in PATCH]
turned = [[1 - v for v in row] for row in PATCH]
assert (red(PATCH), red(mirrored), red(turned)) == (24, 24, 12)
assert (grade(PATCH), grade(mirrored), grade(turned)) == ("export", "export", "shop")


def photo(p):
    return matrix(grid(p, "red pixels", scale=(0, 1), numbers=False))


still(
    "Mirrored, the apple has the same red share, 24 of 36 pixels. With its colours turned it has 12, and the label is wrong.",
    column(photo(PATCH), title="a training photo", note="24 of 36 red: 0.67, export"),
    column(photo(mirrored), title="mirrored", note="24 of 36 red: still export"),
    column(photo(turned), title="colours turned", note="12 of 36: 0.33, shop, not export"),
)
