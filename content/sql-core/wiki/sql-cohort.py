"""Retention of one group on the exact day 1, 3 and 7."""

from visuals import records, step

LATER = {"Nour": {1, 3, 7}, "Ivo": {3}, "Mei": {1, 6}, "Lena": {7}}
DAYS = [1, 3, 7]
NAMES = list(LATER)
back = {day: [n for n, name in enumerate(NAMES) if day in LATER[name]] for day in DAYS}
assert {day: len(who) for day, who in back.items()} == {1: 2, 3: 2, 7: 2}


def table(upto, **marks):
    rows = [
        ["" if n >= upto else "yes" if day in LATER[name] else "no" for n, day in enumerate(DAYS)]
        for name in NAMES
    ]
    return records(["name", "day 1", "day 3", "day 7"], [[name, *row] for name, row in zip(NAMES, rows, strict=True)], **marks)


def share(day):
    return f"{len(back[day])} of {len(NAMES)}, or {100 * len(back[day]) // len(NAMES)} percent"


step("Four learners who joined on the same day. This is the group, and all four count.", table(0, open=range(4)))
step(f"Who submitted something exactly 1 day later? {share(1)}.", table(1, focus="day 1", now=back[1]))
step(f"3 days later: {share(3)}. They are not the same people.", table(2, focus="day 3", now=back[3]))
step(f"7 days later: {share(7)}. Mei came back on day 6, which is not day 7.", table(3, focus="day 7", now=back[7], bad=2))
