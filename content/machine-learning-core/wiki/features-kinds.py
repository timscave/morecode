"""Three ways to give a category to a model: a column each, an ordered number, an embedding."""

from visuals import column, records, still

ROWS = [
    ("kind", "city, road, kids", "one column each"),
    ("wear", "poor to like new", "ordered number"),
    ("model", "50,000 names", "an embedding"),
]
still(
    "A kind has no order, so one column each. Wear has one, so a number. 50,000 names get an embedding.",
    column(records(["feature", "its values"], [[f, v] for f, v, _ in ROWS], now=0), title="The category"),
    column(records(["feature", "given as"], [[f, how] for f, _, how in ROWS], now=0), title="How a model gets it"),
)
