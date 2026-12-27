"""How many days a canary needs to see a difference of a given size, at 1%, 10% and 50% of the requests: the
count of offline-and-online-evaluation (a 5% risk and 80% power), for groups of unequal size."""

from statistics import NormalDist

from visuals import column, records, still

REQUESTS, RENTALS = 10_400, 10_000  # a day's requests and rentals at Borrowbench
Z = NormalDist().inv_cdf(0.975) + NormalDist().inv_cdf(0.8)
assert round(Z * Z, 2) == 7.85  # the 7.85 of the lesson on tests


def days(a, b, share, per_day):
    """Days until a canary with `share` of the requests, and the rest on the old version, can tell rate a from rate b."""
    return Z * Z * (a * (1 - a) / (1 - share) + b * (1 - b) / share) / (per_day * (b - a) ** 2)


EFFECTS = [  # what a canary should see, the old rate, the new rate, and what the rate is counted over
    ("falls back on 5 in 100, not 1", 0.01, 0.05, REQUESTS),
    ("declines 4.6 in 100, not 3.8", 0.038, 0.046, REQUESTS),
    ("bad rentals 0.8 in 1,000, not 1.0", 0.001, 0.0008, RENTALS),
]
found = [[days(a, b, s, per_day) for s in (0.01, 0.10, 0.50)] for _, a, b, per_day in EFFECTS]
# A half-and-half test of bad rentals needs the 353,000 rentals a group of the lesson on tests, 14 weeks with the claims.
assert round(RENTALS * found[2][2] / 2, -3) == 353_000 and round(found[2][2]) == 71
assert round(1588 / 365, 1) == 4.4


def shown(d):
    return f"{d:,.0f}" if d >= 10 else f"{d:.1f}" if d >= 1 else f"{d:.2f}"


assert [[shown(d) for d in row] for row in found] == [["2.2", "0.23", "0.05"], ["52", "5.7", "1.9"], ["1,588", "179", "71"]]
still(
    "Days a canary needs to tell the old rate from the new: 5% risk, 80% power, rates in the text.",
    column(
        records(["old/new", "1%", "10%", "50%"], [[label, *(shown(d) for d in row)] for label, row in zip(("fallback 1/5", "decline 3.8/4.6", "bad 1.0/0.8"), found)], focus="10%", now=2),
        title="A canary of",
        note="days; rates in 100 requests, bad in 1,000 rentals",
    ),
)
