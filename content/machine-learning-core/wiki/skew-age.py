"""Lea's average days late at 14:20 on a Tuesday, read from a nightly job, a job that runs by the
minute and the rentals themselves, and what each costs Borrowbench."""

from datetime import datetime

from visuals import column, records, still

# Lea's last four rentals came back 0, 0, 0 and 4 days late; at 09:10 on Tuesday she returns a fifth, 6 days late.
BEFORE = [0, 0, 0, 4]
AFTER = BEFORE + [6]
nightly, fresh = sum(BEFORE) / len(BEFORE), sum(AFTER) / len(AFTER)
assert (nightly, fresh) == (1.0, 2.0)

readable = datetime(2026, 3, 3, 2, 30)  # the night job counts at 02:00 and its number can be read from 02:30
asked = datetime(2026, 3, 3, 14, 20)
assert asked.weekday() == 1  # a Tuesday
age = asked - readable  # as in the lesson on the feature store: from when it could be read
minutes = int(age.total_seconds() // 60)
assert (minutes // 60, minutes % 60) == (11, 50)

still(
    "At 14:20 Lea's number is 1.0 from the nightly job and 2.0 from the others, which count her 09:10 return.",
    column(
        records(
            ["way", "value", "age"],
            [["nightly", f"{nightly:.1f}", "11 h 50 min"], ["each minute", f"{fresh:.1f}", "under 1 min"], ["in the request", f"{fresh:.1f}", "as rentals"]],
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
