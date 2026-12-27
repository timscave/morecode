"""Top two of each role: number inside, filter outside."""

from visuals import records, step

STAFF = [("Suki", "barista", 15.5), ("Wren", "baker", 18), ("Pavel", "barista", 15), ("Tomas", "baker", 17.5), ("Zeno", "barista", 13.5), ("Uma", "baker", 16)]
COLS = ["role", "name", "wage", "place"]
lined = sorted(STAFF, key=lambda row: (row[1], -row[2]))
place = [1 + sum(o[1] == row[1] and o[2] > row[2] for o in lined) for row in lined]
assert place == [1, 2, 3, 1, 2, 3]


def table(rows, places=None, **marks):
    return records(COLS, [[role, name, f"{w:.2f}", places[n] if places else ""] for n, (name, role, w) in enumerate(rows)], **marks)


step("Six people in two roles. Who are the two best paid of **each**?", table(STAFF))
step("`PARTITION BY role ORDER BY hourly_wage DESC`: each role by itself, the highest first.", table(lined, now=range(3), open=range(3, 6)))
step("`row_number()` counts, and starts again at 1 with the next role.", table(lined, place, focus="place", now=[0, 3]))
keep = [n for n, p in enumerate(place) if p <= 2]
step("The query around it keeps `place <= 2`. That is two rows from each role.", table(lined, place, done=keep, bad=[2, 5]))
