"""A missing age: drop the rows, fill it in with the mean, or fill it in and say so in a column of its own."""

from visuals import records, step

BIKES = [(1, 570), (2, 530), (2, 475), (3, 570), (4, 515), (5, 405), (6, 430), (7, 325)]  # eight of the ten
MISSING = [3, 6]  # rows 3 and 6 were listed without an age
known = [age for i, (age, _) in enumerate(BIKES) if i not in MISSING]
MEAN = sum(known) / len(known)
assert (known, MEAN) == ([1, 2, 2, 4, 5, 7], 3.5)  # from the training rows that have an age
assert [BIKES[i][1] for i in MISSING] == [570, 430]


def table(used=False, flag=False, drop=False):
    rows = []
    for i, (age, price) in enumerate(BIKES):
        listed = "?" if i in MISSING else str(age)
        filled = f"{MEAN}" if i in MISSING else str(age)
        rows.append([listed, filled if used else "—", ("1" if i in MISSING else "0") if flag else "—", f"€{price}"])
    return records(["age", "used", "flag", "price"], rows, focus="used" if used else None, bad=MISSING if drop else [])


step("Eight sold bikes, two listed without an age: `?`. A model needs a number in every cell, and nothing is filled in yet.", table())
step("Drop the rows: 6 bikes are left. The two prices, €570 and €430, are lost, and a later bike with no age gets no price.", table(drop=True))
step(f"Fill in the mean of the 6 ages that are there, **{MEAN}**. Every row is kept, and the filled ages look like real ones.", table(used=True))
step("Fill in, and add a column that says which were filled: `flag` is 1. The model can see which ages were guessed.", table(used=True, flag=True))
