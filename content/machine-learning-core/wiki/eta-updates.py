"""Nora's order: the time on the list from the linear model before she orders, then, on the way, the time left from
the stages still to come. The estimate moves at each event and ends near the real arrival."""

import math
import random

from visuals import box, column, line, plot, point, still

PAID, READY, PICKED, ARRIVED = 0, 15, 17, 24.6  # minutes after paying (19:02), as they happened: made up
SHOWN, RANGE = 26.9, (17.3, 31.3)  # the list's time and the checkout's range for this order, from eta-measures.py's model


def quantile(values, p):
    values = sorted(values)
    i = p * (len(values) - 1)
    low = int(i)
    high = min(low + 1, len(values) - 1)
    return values[low] + (values[high] - values[low]) * (i - low)


# The stages still to come, as in eta-stages.py: the courier's wait and the road, and then the road alone.
rng = random.Random(5)
courier, road = [], []
for _ in range(20_000):
    rng.gauss(0, 0.3)  # the kitchen's draw, done already
    courier.append(rng.expovariate(1 / 4))
    road.append(7.2 * math.exp(rng.gauss(0, 0.15)))
LEFT_AT_READY = round(quantile([c + r for c, r in zip(courier, road)], 0.75), 1)
LEFT_AT_PICKUP = round(quantile(road, 0.75), 1)
assert (LEFT_AT_READY, LEFT_AT_PICKUP) == (13.0, 8.0)
AT_READY, AT_PICKUP = READY + LEFT_AT_READY, PICKED + LEFT_AT_PICKUP
assert (AT_READY, AT_PICKUP) == (28.0, 25.0) and round(ARRIVED) == 25

still(
    "Before: 27 min, range 17 to 31. Ready late at 15 min: 28. Picked up at 17: 25. Arrived at 24.6.",
    column(
        plot(
            ("minutes since paying", 0, 30),
            ("estimate (min)", 15, 35),
            points=[point(PAID, SHOWN), point(READY, AT_READY, label="ready"), point(PICKED, AT_PICKUP, label="picked up"), point(ARRIVED, ARRIVED, label="arrived", mark="now")],
            lines=[line([(PAID, SHOWN), (READY, SHOWN), (READY, AT_READY), (PICKED, AT_READY), (PICKED, AT_PICKUP), (ARRIVED, AT_PICKUP)])],
            areas=[box(left=0, right=READY, bottom=RANGE[0], top=RANGE[1])],
        ),
        title="Shaded: her range, 17 to 31 min",
    ),
)
