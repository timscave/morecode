"""LAG: each day reads the row before it."""

from visuals import records, step

DAILY = [("2 March", 2), ("3 March", 3), ("4 March", 1), ("5 March", 1)]
COLS = ["day", "submissions", "lag", "change"]


def rows(known):
    found = []
    for n, (day, count) in enumerate(DAILY):
        before = DAILY[n - 1][1] if n else None
        shown = n < known
        lag = ("NULL" if before is None else before) if shown else ""
        change = ("NULL" if before is None else f"{count - before:+d}" if count != before else "0") if shown else ""
        found.append([day, count, lag, change])
    return found


assert [row[3] for row in rows(4)] == ["NULL", "+1", "-2", "0"]
SAY = [
    "The first day has no row before it. `lag` gives NULL, and so the change is NULL too.",
    "3 March reads the 2 of the row above, and works out 3 − 2: one more.",
    "4 March reads the 3. 1 − 3: two fewer.",
    "5 March reads the 1. No change is 0, which is not the same as NULL.",
]
for n, say in enumerate(SAY):
    step(say, records(COLS, rows(n + 1), focus="submissions", now=n, open=n - 1 if n else None))
