"""A still drawing: the pairs of two learners who share a city."""

from visuals import column, records, still

CITY = [(1, "Nour"), (3, "Mei")]
pairs = [(a, b) for a in CITY for b in CITY]
keep = [n for n, (a, b) in enumerate(pairs) if a[0] < b[0]]
twice = [n for n, (a, b) in enumerate(pairs) if a[0] != b[0]]
assert len(pairs) == 4 and len(keep) == 1 and len(twice) == 2
rows = [[f"{a[0]} {a[1]}", f"{b[0]} {b[1]}"] for a, b in pairs]


def rest(kept):
    return [n for n in range(4) if n not in kept]


still(
    "Nour and Mei both live in Lisbon. The same city alone gives four pairs.",
    column(records(["a", "b"], rows, done=twice, bad=rest(twice)), title="a.id <> b.id", note="The pair is there twice."),
    column(records(["a", "b"], rows, done=keep, bad=rest(keep)), title="a.id < b.id", note="Once."),
)
