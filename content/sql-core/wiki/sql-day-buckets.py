"""date_trunc: moments become the start of their day, and equal days are one group."""

from visuals import records, step

TIMES = ["2 Mar 08:15", "2 Mar 10:00", "3 Mar 08:05", "3 Mar 19:00", "5 Mar 09:00"]
days = [f"{time[:5]} 00:00" for time in TIMES]
groups = {day: days.count(day) for day in days}
assert list(groups.values()) == [2, 2, 1]


def table(cut, **marks):
    return records(["ordered_at", "day"], [[time, days[n] if n < cut else ""] for n, time in enumerate(TIMES)], **marks)


step("Five orders, at five different times. Grouped as they are, that is five groups.", table(0))
step("`date_trunc('day', ordered_at)` sets the hours and minutes to zero.", table(1, focus="day", now=0))
step("8:15 and 10:00 of the same day become the **same** value.", table(2, focus="day", now=[0, 1]))
step("The same for the others. Three different values are left.", table(5, focus="day", now=[2, 3], open=4))
step(
    "Group by that value: " + ", ".join(f"{n} on {day[:5]}" for day, n in groups.items()) + ". 4 March is missing, as no row has it.",
    table(5, focus="day", done=range(5)),
)
