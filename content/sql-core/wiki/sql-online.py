"""How many are online: +1 for each start, -1 for each end, and the running total."""

from visuals import records, step

SESSIONS = [("8:50", "9:30"), ("9:10", "9:40"), ("9:20", "10:00"), ("9:40", "10:10")]


def minutes(time):
    hour, minute = time.split(":")
    return int(hour) * 60 + int(minute)


changes = {}
for begin, end in SESSIONS:
    changes[begin] = changes.get(begin, 0) + 1
    changes[end] = changes.get(end, 0) - 1
moments = sorted(changes, key=minutes)
online = [sum(changes[m] for m in moments[: n + 1]) for n in range(len(moments))]
assert online == [1, 2, 3, 2, 2, 1, 0]


def table(known, **marks):
    rows = [[m, f"{changes[m]:+d}" if changes[m] else "+1 -1", online[n] if n < known else ""] for n, m in enumerate(moments)]
    return records(["moment", "change", "online"], rows, **marks)


step("Four sessions, written as changes in order of time: +1 for a start, -1 for an end.", table(0, focus="change"))
step("Each start puts one more online. At 9:20 there are 3.", table(3, focus="online", now=range(3)))
step("At 9:30 the first one leaves: 2.", table(4, focus="online", now=3))
step("At 9:40 one leaves and one comes. Added up first, that is 0, so it stays at 2.", table(5, focus="online", now=4))
step("At the end nobody is left. The most at once was 3, from 9:20.", table(7, focus="online", done=2))
