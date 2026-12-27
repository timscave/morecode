"""One 6 × 6 patch of a photo with a bruise, and three answers a network can give about it: one grade
for the photo, a box around the bruise, or a label for every pixel."""

from visuals import column, grid, matrix, still

# Brightness 0 to 9: skin is 8, the bruise 2 or 3.
PATCH = [
    [8, 8, 8, 8, 8, 8],
    [8, 8, 8, 2, 3, 8],
    [8, 8, 8, 2, 2, 8],
    [8, 8, 8, 3, 2, 8],
    [8, 8, 8, 8, 8, 8],
    [8, 8, 8, 8, 8, 8],
]
bruise = [(i, j) for i, row in enumerate(PATCH) for j, v in enumerate(row) if v <= 3]
assert len(bruise) == 6
top, bottom = min(i for i, _ in bruise), max(i for i, _ in bruise)
left, right = min(j for _, j in bruise), max(j for _, j in bruise)
box = (top, left, bottom - top + 1, right - left + 1)
assert box == (1, 3, 3, 2)  # row 2 to 4, column 4 to 5: a box of 3 × 2 pixels

# Pomwick's real photos are 64 × 64: one label for each pixel is 4,096 labels.
assert 64 * 64 == 4096


def photo(**how):
    return matrix(grid(PATCH, "photo patch", scale=(0, 9), numbers=False, **how))


still(
    "From the same photo: one grade, a box around the bruise, or a label for every pixel.",
    column(photo(window=(0, 0, 6, 6)), title="classify", note="one answer: 3 numbers, one for each grade"),
    column(photo(window=box), title="detect", note="a box and a grade for each bruise"),
    column(photo(bad=bruise), title="segment", note="a label for each of 4,096 pixels"),
)
