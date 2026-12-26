"""A new search ranking scores better on last month's searches, and worse with renters."""

import math

from visuals import records, step

# Assumed: on last month's searches that ended in a booking, how often the booked tool is in the
# top 5 of each ranking.
OFFLINE = {"old": 0.38, "new": 0.42}
# The A/B test: a week, 250,000 renters a group, and the share of them who book.
N = 250_000
ONLINE = {"old": 0.100, "new": 0.096}
gap = ONLINE["new"] - ONLINE["old"]
half = 1.96 * math.sqrt(sum(p * (1 - p) / N for p in ONLINE.values()))
assert round(100 * gap, 1) == -0.4 and round(100 * half, 2) == 0.16
assert gap + half < 0  # the whole interval is below 0: it is no chance


def pct(p):
    return f"{100 * p:.1f}%"


def picture(online=False, bad=None):
    rows = [
        ["top 5, offline", f"{100 * OFFLINE['old']:.0f}%", f"{100 * OFFLINE['new']:.0f}%"],
        ["booked, A/B", pct(ONLINE["old"]) if online else "not run", pct(ONLINE["new"]) if online else "not run"],
    ]
    return records(["measure", "old", "new"], rows, focus="new", now=0 if not online else 1)


step(
    "On last month's searches the booked tool is in the new ranking's top 5 more often: 42% to 38%.",
    picture(),
)
step(
    "In an A/B test, fewer renters who see it book: **9.6%** against 10.0%, −0.4 ± 0.16 points.",
    picture(online=True, bad=1),
)
step(
    "It put popular tools first: booked last month, but often already out on the day asked.",
    picture(online=True, bad=1),
)
