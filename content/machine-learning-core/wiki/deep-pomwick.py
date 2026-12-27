"""Pomwick's size: the numbers the lessons of Deep learning go on using."""

from visuals import at, column, scene, still

APPLES, EXPORT, LABELLED = 1_000_000, 6 / 10, 60_000
assert APPLES * EXPORT == 600_000

s = scene(wide=(680, 112), narrow=(340, 330))
FIGURES = [("apples", "file", "1,000,000", "photos a day", 28), ("export", "table", "600,000", "export grade", 268), ("graded", "person", "60,000", "graded by people", 490)]
for i, (id, icon, figure, what, x) in enumerate(FIGURES):
    s.part(id, icon, at(x, 74, 0.9, beside=True), at(60, 42 + i * 120, 0.9, beside=True), name=figure, note=what, big=True)
s.wire("grade", "apples", "export", label="6 in 10", points=[(150, 40), (242, 40)], label_at=(170, 28), narrow={"points": [(60, 78), (60, 126)], "label_at": (76, 106)})
still(
    "Assumed: a photo of each of 1 million apples a day, 6 in 10 export grade; people graded 60,000.",
    column(s.draw(now=["grade"])),
)
