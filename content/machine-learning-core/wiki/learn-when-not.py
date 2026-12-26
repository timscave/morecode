"""Three questions where a model is not the answer: a rule is enough, there is no data, nobody acts."""

from visuals import at, column, scene, still

CASES = [
    ("A rule is exact", "price a typo?", "a rule"),
    ("No examples", "e-cargo price?", "collect sales"),
    ("Nobody acts", "tomorrow's views", "nothing"),
]
s = scene(wide=(680, 210), narrow=(340, 370))
values = {}
for i, (why, question, instead) in enumerate(CASES):
    y = 36 + i * 64
    top = 8 + i * 120
    s.part(f"why{i}", "block", at(90, y, size=(160, 54)), at(170, top + 18, size=(300, 36)))
    s.part(f"q{i}", "block", at(305, y, size=(230, 54)), at(92, top + 74, size=(150, 52)), name="Cranklet asks")
    s.part(f"do{i}", "block", at(555, y, size=(230, 54)), at(248, top + 74, size=(150, 52)), name="instead")
    values |= {f"why{i}": why, f"q{i}": question, f"do{i}": instead}
still(
    "Three questions on Cranklet where a model is the wrong tool: a rule says it exactly, no cargo e-bike has sold, or no one would use the answer.",
    column(s.draw(values=values)),
)
