"""A correlated subquery, one problem at a time."""

from visuals import records, step

ROWS = [("Two Bowls", "arrays", 10), ("Lost Keys", "arrays", 20), ("Train Yard", "graphs", 45), ("Night Shift", "graphs", 30), ("Glass Clock", "graphs", 30)]
COLS = ["title", "topic", "minutes"]


def average(topic):
    found = [m for _, t, m in ROWS if t == topic]
    return sum(found) / len(found)


assert (average("arrays"), average("graphs")) == (15, 35)
answer = [n for n, (_, topic, m) in enumerate(ROWS) if m > average(topic)]
assert answer == [1, 2]


def look(n, say):
    _, topic, m = ROWS[n]
    group = [k for k, row in enumerate(ROWS) if row[1] == topic and k != n]
    note = f"{m} against {average(topic):g}"
    step(say, records(COLS, ROWS, focus="topic", now=n, open=group, notes={n: note}))


look(0, "Two Bowls is about `arrays`. The inner query takes the average of the arrays: 15. So 10 is not longer.")
look(1, "Lost Keys, the same topic and the same average: 20 is more than 15.")
look(2, "Train Yard is about `graphs`. The inner query runs again, for another topic: 35. And 45 is more.")
look(3, "Night Shift: 30 against 35. Not longer.")
step("Each row was compared with its own topic. Two are longer than usual.", records(COLS, ROWS, done=answer))
