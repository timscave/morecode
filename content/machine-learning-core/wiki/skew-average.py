"""One feature, the average days late of Sam's rentals, worked out by the training job and by the
server in two ways: one counts an empty value as 0 days, the other skips it."""

from visuals import array, step

SAM = [None, None, 3, None, 2]  # days late of his last 5 rentals; empty (None) when a tool came back on time


def training_job(days):
    """Python code of the training job: an empty value is 0 days late."""
    return sum(d or 0 for d in days) / len(days)


def server_query(days):
    """The server's `AVG(days_late)`: SQL's AVG skips empty values. With none left it is NULL, which this
    server turns into 0 (a COALESCE), as the training job would get."""
    found = [d for d in days if d is not None]
    return sum(found) / len(found) if found else 0.0


assert training_job(SAM) == 1.0 and server_query(SAM) == 2.5
assert (0 + 0 + 3 + 0 + 2) / 5 == 1.0 and (3 + 2) / 2 == 2.5 and 2.5 - 1.0 == 1.5

STORED = ["empty" if d is None else str(d) for d in SAM]
FILLED = [str(d or 0) for d in SAM]

step(
    "Sam's last 5 rentals. The table keeps the days late, and leaves a tool that came back on time **empty**.",
    array(STORED),
)
step(
    "The training job counts an empty one as 0: (0 + 0 + 3 + 0 + 2) ÷ 5 = **1.0** days late.",
    array(FILLED, now=range(5)),
)
step(
    "The server asks its database for `AVG(days_late)`, which skips the empty ones: (3 + 2) ÷ 2 = **2.5**.",
    array(STORED, now=[2, 4]),
)
step(
    "The check learned from 1.0s. Sam gets 2.5, with no error: **1.5 days** apart for one renter.",
    array(STORED, bad=[2, 4]),
)
