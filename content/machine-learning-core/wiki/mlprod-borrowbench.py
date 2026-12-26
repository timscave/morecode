"""Borrowbench's size: the numbers the lessons of ML in production go on using."""

from visuals import at, column, scene, still

REQUESTS, DECLINED, BAD = 10_400, 400, 1 / 1_000
RENTALS = REQUESTS - DECLINED
assert RENTALS == 10_000 and RENTALS * BAD == 10

s = scene(wide=(680, 112), narrow=(340, 330))
FIGURES = [("requests", "phone", "10,400", "requests a day", 28), ("rentals", "file", "10,000", "rentals a day", 268), ("bad", "shield", "10", "bad rentals a day", 500)]
for i, (id, icon, figure, what, x) in enumerate(FIGURES):
    s.part(id, icon, at(x, 74, 0.9, beside=True), at(60, 42 + i * 120, 0.9, beside=True), name=figure, note=what, big=True)
s.wire("check", "requests", "rentals", label="400 declined", points=[(150, 40), (242, 40)], label_at=(150, 28), narrow={"points": [(60, 78), (60, 126)], "label_at": (76, 106)})
s.wire("rate", "rentals", "bad", label="1 in 1,000", points=[(330, 40), (466, 40)], label_at=(354, 28), narrow={"points": [(60, 198), (60, 246)], "label_at": (76, 226)})
still(
    "Assumed: the rental check declines 400 of 10,400 requests a day. 1 rental in 1,000 goes bad: 10 a day.",
    column(s.draw(now=["check", "rate"])),
)
