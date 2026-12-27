"""A still drawing: what `city <> 'Lisbon'` says about each of six learners."""

from visuals import column, records, still

LEARNERS = [("Nour", "Lisbon"), ("Ivo", "Oslo"), ("Mei", "Lisbon"), ("Lena", None), ("Otis", "Turin"), ("Ines", "Oslo")]


def test(city):
    return "unknown" if city is None else str(city != "Lisbon").lower()


rows = [[name, city or "NULL", test(city)] for name, city in LEARNERS]
kept = [n for n, row in enumerate(rows) if row[2] == "true"]
lost = [n for n, row in enumerate(rows) if row[2] == "unknown"]
assert len(kept) == 3 and lost == [3]
still(
    "`WHERE` keeps what is true. Lena has no city: unknown is not true, so she is dropped too.",
    column(records(["name", "city", "city <> 'Lisbon'"], rows, done=kept, bad=lost)),
)
