"""A listing's raw values, and the numbers the model gets from each."""

from visuals import column, records, still

KINDS = ["city", "road", "kids"]
WEAR = ["poor", "fair", "good", "like new"]
LISTING = {"age": 4, "kind": "city", "wear": "like new", "photos": 6}
one_hot = ", ".join("1" if k == LISTING["kind"] else "0" for k in KINDS)
assert one_hot == "1, 0, 0" and WEAR.index(LISTING["wear"]) + 1 == 4

rows = [
    ["age", "4 years", "4"],
    ["kind", "city", one_hot],
    ["wear", "like new", "4"],
    ["photos", "6", "6"],
]
still(
    "A model reads numbers: age and photos already are, the kind becomes three columns, wear a number 1 to 4.",
    column(records(["feature", "listing says", "model gets"], rows, focus="model gets")),
)
