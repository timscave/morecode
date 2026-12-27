"""Augmentation on a 6 × 6 patch of an apple photo: the apple's pixels are red or green. Mirroring keeps
the red share and so the grade, which does not depend on left and right; turning the hue takes the red
away, and the label no longer fits. The grade rule is assumed."""

from visuals import column, grid, matrix, still

BACKGROUND, GREEN, RED = 0, 1, 2
PATCH = [
    [0, 0, 2, 2, 0, 0],
    [0, 2, 2, 2, 2, 0],
    [2, 2, 2, 2, 2, 1],
    [2, 2, 2, 2, 1, 1],
    [0, 2, 2, 1, 1, 0],
    [0, 0, 2, 1, 0, 0],
]
EXPORT_FROM = 0.6  # assumed: export grade needs at least this share of the apple's pixels red


def apple(p):
    return sum(v != BACKGROUND for row in p for v in row)


def red(p):
    return sum(v == RED for row in p for v in row)


def grade(p):
    return "export" if red(p) / apple(p) >= EXPORT_FROM else "shop"


mirrored = [row[::-1] for row in PATCH]
# A turn of the hue by a third of the circle takes red to green and green to blue: no pixel is red.
turned = [[BACKGROUND if v == BACKGROUND else GREEN for v in row] for row in PATCH]
assert (apple(PATCH), apple(mirrored), apple(turned)) == (24, 24, 24)
assert (red(PATCH), red(mirrored), red(turned)) == (18, 18, 0)
assert (grade(PATCH), grade(mirrored), grade(turned)) == ("export", "export", "shop")
assert 18 / 24 == 0.75


def photo(p):
    return matrix(grid(p, "photo patch", scale=(0, 2), numbers=False))


still(
    "Assumed rule: export needs 0.6 of the apple's pixels red. Mirrored, 18 of 24 stay red. With the hue turned, none are.",
    column(photo(PATCH), title="a training photo", note="18 of 24 red: 0.75, export"),
    column(photo(mirrored), title="mirrored", note="18 of 24 red: still export"),
    column(photo(turned), title="hue turned", note="0 of 24 red: shop, not export"),
)
