"""The six steps every machine learning case study follows, and the question each one answers."""

from visuals import at, column, scene, still

STEPS = [
    ("Problem framing", "what to predict", "person"),
    ("Metrics", "what a mistake costs", "shield"),
    ("Data and features", "labels and inputs", "table"),
    ("Model", "simplest first", "server"),
    ("Serving and monitoring", "time and watching", "clock"),
    ("Deep dives", "the hard parts", "key"),
]
s = scene(wide=(690, 250), narrow=(340, 366))
for i, (name, note, icon) in enumerate(STEPS):
    s.part(f"s{i}", icon, at(118 + i % 3 * 226, 44 + i // 3 * 126, 0.82), at(104 + i % 2 * 150, 40 + i // 2 * 126, 0.82), name=name, note=note, number=i + 1)
for i in (1, 2, 4, 5):
    s.wire(f"w{i}", f"s{i - 1}", f"s{i}", plain=True, narrow=False)
still("The same six steps in every design, in this order, starting with what to predict.", column(s.draw(now="s1")))
