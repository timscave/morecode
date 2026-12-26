"""Which kinds of model need their features on one scale, and which do not."""

from visuals import at, column, scene, still

ROWS = [
    ("Linear, descent", "needs it", "one η for all w", True),
    ("Neighbors", "needs it", "distances", True),
    ("SVMs, k-means", "needs it", "distances", True),
    ("Neural nets", "needs it", "descent, one η", True),
    ("Trees, boosting", "no need", "only the order", False),
]
s = scene(wide=(680, 290), narrow=(340, 480))
values = {}
for i, (model, verdict, why, needs) in enumerate(ROWS):
    y = 34 + i * 55
    top = 8 + i * 94
    s.part(f"model{i}", "block", at(130, y, size=(240, 48)), at(110, top + 22, size=(210, 40)), name="model")
    s.part(f"verdict{i}", "block", at(350, y, size=(150, 48)), at(280, top + 22, size=(110, 40)), name="scaling")
    s.part(f"why{i}", "block", at(560, y, size=(220, 48)), at(170, top + 70, size=(320, 40)), name="because")
    values |= {f"model{i}": model, f"verdict{i}": verdict, f"why{i}": why}
yes = [f"{k}{i}" for i, row in enumerate(ROWS) if row[3] for k in ("model", "verdict", "why")]
no = [f"{k}{i}" for i, row in enumerate(ROWS) if not row[3] for k in ("model", "verdict", "why")]
still(
    "Models that use distances, or fit by descent, need features on one scale. Trees only compare a feature with a cut, so any change that keeps the order leaves them as they were.",
    column(s.draw(values=values, now=yes, done=no)),
)
