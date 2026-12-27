"""Omar's average days late is worked out each night. A training row for one of his rentals joined
to the newest night gets numbers from after the request; joined to the newest night before it, it
gets what the server could have read."""

from visuals import records, step

# What each night wrote for Omar: his average days late over the rentals back by then (0 for a tool on time).
RENTALS = [("Feb 12", 0), ("Feb 20", 0), ("Feb 27", 0), ("Mar 11", 4), ("Mar 27", 6)]  # when each came back
NIGHTS = [("Mar 1", 3), ("Mar 15", 4), ("Mar 29", 5)]  # the night, and how many rentals were back by then
DAYS_LATE = [d for _, d in RENTALS]


def average(count):
    return sum(DAYS_LATE[:count]) / count


NUMBER = {night: average(count) for night, count in NIGHTS}
assert NUMBER == {"Mar 1": 0.0, "Mar 15": 1.0, "Mar 29": 2.0}
assert (0 + 0 + 0 + 4) / 4 == 1.0 and (0 + 0 + 0 + 4 + 6) / 5 == 2.0

DAY = {"Mar 1": 1, "Mar 4": 4, "Mar 15": 15, "Mar 20": 20, "Mar 29": 29}
REQUESTS = [("Mar 4", "good"), ("Mar 20", "bad")]  # Omar's two requests, and how their rentals ended; the Mar 20 tool came back broken, 6 days late


def as_today(request):
    """The newest night of all."""
    return NUMBER[max(NUMBER, key=DAY.get)]


def as_then(request):
    """The newest night before the request: what the server could have read."""
    before = [night for night in NUMBER if DAY[night] < DAY[request]]
    return NUMBER[max(before, key=DAY.get)]


assert [as_today(r) for r, _ in REQUESTS] == [2.0, 2.0]
assert [as_then(r) for r, _ in REQUESTS] == [0.0, 1.0]
# The newest night counts the rental of Mar 20, 6 days late, which the check is asked about on Mar 20.
assert average(5) - average(4) == 1.0

LOG = sorted(
    [(night, f"night {NUMBER[night]:.1f}") for night in NUMBER] + [(r, f"{label} rental") for r, label in REQUESTS],
    key=lambda row: DAY[row[0]],
)
assert [d for d, _ in LOG] == ["Mar 1", "Mar 4", "Mar 15", "Mar 20", "Mar 29"]
REQUEST_ROWS = [i for i, (d, _) in enumerate(LOG) if d in dict(REQUESTS)]


def table(joined, now):
    rows = []
    for i, (day, what) in enumerate(LOG):
        rows.append([day, what, joined.get(i, "?" if i in REQUEST_ROWS else "")])
    return records(["day", "what", "joined"], rows, focus="joined", now=now)


step(
    "Omar's nights and his two rentals, in the order they happened. Each rental's row needs a number.",
    table({}, now=REQUEST_ROWS),
)
step(
    "Joined as it is today, both take the newest night, Mar 29: **2.0**.",
    table({i: f"{as_today(LOG[i][0]):.1f}" for i in REQUEST_ROWS}, now=[4, *REQUEST_ROWS]),
)
step(
    "Joined as it was that day, each takes the newest night before it: Mar 4 gets **0.0**, Mar 20 gets **1.0**.",
    table({i: f"{as_then(LOG[i][0]):.1f}" for i in REQUEST_ROWS}, now=[0, 1, 2, 3]),
)
step(
    "Mar 29's 2.0 holds the Mar 20 rental itself, back 6 days late and broken: a leak, as nobody knew it on Mar 20.",
    table({i: f"{as_today(LOG[i][0]):.1f}" for i in REQUEST_ROWS}, now=[3, 4]),
)
