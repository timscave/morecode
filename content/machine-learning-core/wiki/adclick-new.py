"""An ad an hour old has a few hundred views. Its own click rate jumps about; an estimate that starts from what its
text, campaign and advertiser say, worth 2,000 views, moves to its own clicks as they come."""

import random
import statistics

from visuals import column, line, plot, point, still

REAL = 0.015  # made up: the new ad's real chance of a click
START = 0.012  # p₀: what a model of the ad's text, campaign and advertiser says before any view (assumed)
WORTH = 2000  # n: the start counts as 2,000 views (assumed: chosen on last month's new ads)
AN_HOUR, LAST = 1000, 10000  # its views come at 1,000 an hour
SEED = 2  # a typical one, below


def estimate(clicks, views):
    """(c + n p₀) ÷ (v + n): the start as n views with p₀ of them clicked, added to the ad's own."""
    return (clicks + WORTH * START) / (views + WORTH)


def views_of(seed):
    """Clicks after each view, for 10,000 views."""
    rng, clicks, found = random.Random(seed), 0, [0]
    for _ in range(LAST):
        clicks += rng.random() < REAL
        found.append(clicks)
    return found


assert round(estimate(0, 0), 4) == 0.012 and round(estimate(3, 500), 4) == 0.0108  # 27 ÷ 2,500
CLICKS = views_of(SEED)
EVERY = 200
own = [(v, round(100 * CLICKS[v] / v, 3)) for v in range(EVERY, LAST + 1, EVERY)]
start = [(v, round(100 * estimate(CLICKS[v], v), 3)) for v in range(0, LAST + 1, EVERY)]
HOUR = AN_HOUR
assert (CLICKS[HOUR], f"{100 * CLICKS[HOUR] / HOUR:.2f}", f"{100 * estimate(CLICKS[HOUR], HOUR):.2f}") == (10, "1.00", "1.13")
assert (CLICKS[LAST], f"{100 * CLICKS[LAST] / LAST:.2f}", f"{100 * estimate(CLICKS[LAST], LAST):.2f}") == (153, "1.53", "1.47")


def off(seed, v):
    c = views_of(seed)[v]
    return abs(c / v - REAL), abs(estimate(c, v) - REAL)


# Kept from a run of 1,000 seeds (100 to 1,099): after 400 views the own rate is off by 0.47 in 100 on average and the
# estimate by 0.25; after 1,000 views (an hour) 0.31 and 0.21; after 10,000 views 0.10 and 0.09. Checked here on 20.
first = [off(s, 1000) for s in range(100, 120)]
assert statistics.mean(a for a, _ in first) > statistics.mean(b for _, b in first)

still(
    "After an hour: its own rate 1.00, the estimate from p₀ = 1.2 1.13. At 10,000 views: 1.53, 1.47.",
    column(
        plot(
            ("views", 0, LAST),
            ("chance (in 100)", 0.4, 2.4),
            points=[point(HOUR, round(100 * estimate(CLICKS[HOUR], HOUR), 3), mark="now")],
            lines=[line(own[::-1], name="own clicks"), line(start, name="estimate"), line([(0, 100 * REAL), (LAST, 100 * REAL)], dashed=True)],
        ),
        title="A new ad; dashed: its real 1.5",
    ),
)
