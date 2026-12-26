"""Three ways to give a category to a model: a column each, an ordered number, an embedding."""

from visuals import at, column, scene, still

ROWS = [
    ("kind", "city, road, kids", "one column each", "road → 0, 1, 0"),
    ("wear", "poor to like new", "ordered number", "like new → 4"),
    ("model", "50,000 names", "an embedding", "8 numbers"),
]
s = scene(wide=(680, 210), narrow=(340, 380))
values = {}
for i, (feature, what, how, gets) in enumerate(ROWS):
    y = 36 + i * 64
    top = 8 + i * 124
    s.part(f"what{i}", "block", at(100, y, size=(180, 54)), at(170, top + 20, size=(300, 44)), name=feature)
    s.part(f"how{i}", "block", at(350, y, size=(230, 54)), at(92, top + 82, size=(150, 52)), name="way")
    s.part(f"gets{i}", "block", at(580, y, size=(190, 54)), at(248, top + 82, size=(150, 52)), name="model gets")
    values |= {f"what{i}": what, f"how{i}": how, f"gets{i}": gets}
still(
    "Each category is turned into numbers. A kind has no order, so each gets a column. Wear has an order, so one number will do. A model name has too many values for columns.",
    column(s.draw(values=values, now=["what0", "how0", "gets0"])),
)
