"""Three kinds of learning: what each is given and what it gives back, on Cranklet."""

from visuals import at, column, scene, still

KINDS = [
    ("Supervised", "bikes + prices", "a price"),
    ("Unsupervised", "listings alone", "groups of alike"),
    ("Reinforcement", "a reward per try", "what to try"),
]
s = scene(wide=(680, 210), narrow=(340, 370))
values = {}
for i, (kind, given, gives) in enumerate(KINDS):
    y = 36 + i * 64
    top = 8 + i * 120
    s.part(f"kind{i}", "block", at(90, y, size=(160, 54)), at(170, top + 18, size=(300, 36)))
    s.part(f"given{i}", "block", at(305, y, size=(230, 54)), at(92, top + 74, size=(150, 52)), name="is given")
    s.part(f"gives{i}", "block", at(555, y, size=(230, 54)), at(248, top + 74, size=(150, 52)), name="gives back")
    values |= {f"kind{i}": kind, f"given{i}": given, f"gives{i}": gives}
still(
    "What each kind is given and what it gives back. The first has the answer for every example, the second none, the third only a reward after each try.",
    column(s.draw(values=values, now=["kind0", "given0", "gives0"])),
)
