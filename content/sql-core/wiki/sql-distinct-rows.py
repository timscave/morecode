"""A still drawing: DISTINCT of one column, and of two."""

from visuals import array, column, records, still

PEOPLE = [("Nour", "Lisbon"), ("Ivo", "Oslo"), ("Mei", "Lisbon"), ("Ines", "Oslo")]
cities = sorted({city for _, city in PEOPLE})
pairs = sorted(set(PEOPLE), key=lambda row: (row[1], row[0]))
assert len(cities) == 2 and len(pairs) == 4

still(
    "Two rows are the same when **every** selected column is the same.",
    column(array(cities, done=[0, 1]), title="DISTINCT city", note="Four rows become two: each city once."),
    column(
        records(["name", "city"], pairs),
        title="DISTINCT name, city",
        note="No two rows are equal, so none is dropped.",
    ),
)
