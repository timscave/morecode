"""A table of examples: one row for each bike, its features, its label, and the bike to predict."""

from visuals import column, records, still

# Five of the ten city bikes of `linear-regression`: age in years, and the price they sold for. The number
# of photos is assumed.
BIKES = [(1, 6, 570), (2, 4, 530), (2, 5, 475), (3, 8, 570), (4, 3, 515)]
NEW = (4, 5)  # a listing that has just come in: its price is what the model is asked for

rows = [[str(age), str(photos), f"€{price}"] for age, photos, price in BIKES] + [[str(NEW[0]), str(NEW[1]), "?"]]
assert len(rows) == 6 and len(BIKES) == 5
still(
    "One row for each bike. The first two columns are its features, the last is its label. The last row is the bike to predict.",
    column(records(["age", "photos", "price"], rows, focus="price", now=5)),
)
