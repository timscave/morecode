"""A question becomes a vector, and its nearest job notes are found by measuring the distance to
every one: exact nearest-neighbour search, on made-up vectors of 2 numbers."""

import math

from visuals import line, plot, point, step

# Twelve of Tidewell's job notes, as made-up vectors of 2 numbers. Notes about the same fault sit
# together, as an embedding model puts them.
NOTES = [
    ("icing", "iced coil", (1.6, 7.6)),
    ("icing", "frost stop", (2.6, 8.4)),
    ("icing", "defrost", (2.8, 6.0)),
    ("icing", None, (1.0, 8.8)),
    ("noise", None, (7.6, 7.8)),
    ("noise", None, (8.6, 6.6)),
    ("noise", None, (8.0, 6.4)),
    ("noise", None, (8.0, 8.8)),
    ("leaks", None, (5.2, 2.0)),
    ("leaks", None, (6.6, 1.4)),
    ("leaks", None, (4.4, 3.0)),
    ("leaks", None, (6.0, 2.8)),
]
QUESTION = (4.6, 6.9)  # "outdoor unit ices up and stops", made up too
K = 3


def distances(question, notes):
    return [math.dist(question, spot) for _, _, spot in notes]


def nearest(question, notes, k):
    """Exact search: the distance to every note, then the k smallest."""
    found = distances(question, notes)
    return sorted(range(len(notes)), key=lambda i: found[i])[:k], found


best, found = nearest(QUESTION, NOTES, K)
assert len(found) == 12 and [NOTES[i][1] for i in best] == ["defrost", "frost stop", "iced coil"]
assert [round(found[i], 1) for i in best] == [2.0, 2.5, 3.1]
assert all(NOTES[i][0] == "icing" for i in best)


def picture(question=False, lines=(), done=()):
    dots = [point(*spot, group, label=name if i in best else None, mark="done" if i in done else None) for i, (group, name, spot) in enumerate(NOTES)]
    if question:
        dots.append(point(*QUESTION, label="question", mark="now"))
    return plot(("1st number", 0, 10), ("2nd number", 0, 10), points=dots, lines=list(lines), groups=("icing", "noise", "leaks"), equal=True)


def gap(i):
    return line([QUESTION, NOTES[i][2]], dashed=True)


step("Twelve of Tidewell's job notes as made-up vectors of 2 numbers. Notes about one fault sit together.", picture())
step("An engineer asks: “outdoor unit ices up and stops”. The same model makes it a vector too.", picture(question=True))
step("Exact search measures the distance to every note: 12 here, 10 million at Tidewell.", picture(question=True, lines=[gap(i) for i in range(12)]))
step(
    "The 3 nearest are the answer: defrost at 2.0, frost stop at 2.5, iced coil at 3.1. All about icing.",
    picture(question=True, lines=[gap(i) for i in best], done=best),
)
