"""A calendar, left joined with the orders."""

from visuals import records, step

ORDERS = {"2 March": [1, 2], "3 March": [3, 5], "5 March": [6], "6 March": [9]}
DAYS = [f"{n} March" for n in range(2, 7)]
counts = [len(ORDERS.get(day, [])) for day in DAYS]
assert counts == [2, 2, 0, 1, 1]


def table(known, counted=False, **marks):
    rows = []
    for n, day in enumerate(DAYS):
        ids = ", ".join(map(str, ORDERS.get(day, []))) or "NULL"
        rows.append([day, ids if n < known else "", counts[n] if counted else ""])
    return records(["day", "order ids", "orders"], rows, **marks)


step("`generate_series` makes a row for each day, whether something happened or not.", table(0))
step("The left join looks for the orders of each day.", table(2, focus="order ids", now=[0, 1]))
step("4 March finds none. A left join keeps it, with NULL.", table(3, focus="order ids", bad=2))
step("The other days find theirs.", table(5, focus="order ids", now=[3, 4], open=2))
step("`count(o.id)` does not count NULL, so the empty day has 0.", table(5, True, focus="orders", done=range(5)))
