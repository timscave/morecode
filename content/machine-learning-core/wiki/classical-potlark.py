"""Potlark's size: the numbers the lessons of Classical models go on using."""

from visuals import at, column, scene, still

SUBSCRIBERS, BOXES, CANCEL = 200_000, 150_000, 1 / 10
assert BOXES / SUBSCRIBERS == 3 / 4  # 3 subscribers in 4 take a box in a week, the others skip it
assert SUBSCRIBERS * CANCEL == 20_000

s = scene(wide=(680, 112), narrow=(340, 330))
FIGURES = [("subs", "person", "200,000", "subscribers", 28), ("boxes", "file", "150,000", "boxes a week", 268), ("gone", "clock", "20,000", "cancel in 4 weeks", 490)]
for i, (id, icon, figure, what, x) in enumerate(FIGURES):
    s.part(id, icon, at(x, 74, 0.9, beside=True), at(60, 42 + i * 120, 0.9, beside=True), name=figure, note=what, big=True)
s.wire("take", "subs", "boxes", label="3 in 4", points=[(150, 40), (242, 40)], label_at=(170, 28), narrow={"points": [(60, 78), (60, 126)], "label_at": (76, 106)})
still(
    "Assumed: 3 subscribers in 4 take a box each week, and 1 in 10 of all subscribers cancels within four weeks: 20,000.",
    column(s.draw(now=["take"])),
)
