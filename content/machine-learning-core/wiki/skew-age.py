"""Lea's average days late at 14:20 on a Tuesday, read from a nightly job, a job that runs by the
minute and the rentals themselves, and what each costs Borrowbench."""

from datetime import datetime

from visuals import column, records, still

# Lea's last four rentals came back 0, 0, 0 and 4 days late; at 09:10 on Tuesday she returns a fifth, 6 days late.
BEFORE = [0, 0, 0, 4]
AFTER = BEFORE + [6]
nightly, fresh = sum(BEFORE) / len(BEFORE), sum(AFTER) / len(AFTER)
assert (nightly, fresh) == (1.0, 2.0)

night_job = datetime(2026, 3, 3, 2, 0)  # the Tuesday's night run
asked = datetime(2026, 3, 3, 14, 20)
assert asked.weekday() == 1  # a Tuesday
age = asked - night_job
minutes = int(age.total_seconds() // 60)
assert (minutes // 60, minutes % 60) == (12, 20)

still(
    "At 14:20 Lea's number is 1.0 from the nightly job and 2.0 from the others, which count her 09:10 return.",
    column(
        records(
            ["way", "value", "age"],
            [["nightly", f"{nightly:.1f}", "12 h 20 min"], ["each minute", f"{fresh:.1f}", "under 1 min"], ["in the request", f"{fresh:.1f}", "0 min"]],
            focus="value",
            now=0,
        ),
        title="Lea's number at 14:20 on Tuesday",
    ),
    column(
        records(
            ["way", "what it asks"],
            [["nightly", "a batch job"], ["each minute", "a job always on"], ["in the request", "part of the 50 ms"]],
            focus="what it asks",
        ),
        title="What each asks of Borrowbench",
    ),
)
