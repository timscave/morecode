"""Duplicates: number the rows inside each address, and keep number 1."""

from visuals import records, step

ROWS = [(1, "rosa@mail.test"), (2, "bram@post.test"), (4, "ROSA@mail.test"), (5, "dario@mail.test"), (6, "Rosa@mail.test")]
lined = sorted(((i, text.lower()) for i, text in ROWS), key=lambda row: (row[1], row[0]))
place = [1 + sum(o[1] == row[1] and o[0] < row[0] for o in lined) for row in lined]
assert place == [1, 1, 1, 2, 3]


def table(rows, numbered=False, **marks):
    return records(["id", "email", "place"], [[i, text, place[n] if numbered else ""] for n, (i, text) in enumerate(rows)], **marks)


same = [n for n, (_, text) in enumerate(lined) if text == "rosa@mail.test"]
step("Five customers. Is somebody there twice?", table(ROWS))
step("In small letters and put together, three of them have one address.", table(lined, focus="email", now=same))
step("`row_number()` counts inside each address, the smallest id first.", table(lined, True, focus="place", now=same))
step("Number 1 stays. The others are the duplicates.", table(lined, True, focus="place", done=[n for n, p in enumerate(place) if p == 1], bad=[n for n, p in enumerate(place) if p > 1]))
