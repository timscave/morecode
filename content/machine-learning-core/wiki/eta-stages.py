"""Nora's kind of order, drawn 20,000 times from the stage times of the made-up sample: the kitchen, the courier's
wait and the road. The 90th percentiles of the stages add up to more than the 90th percentile of the whole."""

import math
import random

from visuals import bars, column, still


def quantile(values, p):
    values = sorted(values)
    i = p * (len(values) - 1)
    low = int(i)
    high = min(low + 1, len(values) - 1)
    return values[low] + (values[high] - values[low]) * (i - low)


# Bristol at dinner, dry, 2.0 km of road and 4 orders already in the kitchen, as in the sample's rules: the kitchen
# 12 minutes times a spread, a wait for the courier of 4 minutes on average, the road 2 + 2.6 × 2.0 = 7.2 minutes.
rng = random.Random(5)
STAGES = {"kitchen": [], "courier": [], "road": []}
for _ in range(20_000):
    STAGES["kitchen"].append(12 * math.exp(rng.gauss(0, 0.3)))
    STAGES["courier"].append(rng.expovariate(1 / 4))
    STAGES["road"].append(7.2 * math.exp(rng.gauss(0, 0.15)))
TOTAL = [k + c + r for k, c, r in zip(*STAGES.values())]
P90 = {name: round(quantile(v, 0.9), 1) for name, v in STAGES.items()}
WHOLE = round(quantile(TOTAL, 0.9), 1)
assert P90 == {"kitchen": 17.6, "courier": 9.3, "road": 8.7} and WHOLE == 31.3
SUM = round(sum(P90.values()), 1)
assert SUM == 35.6
# The promise is the 75th percentile, where the gap is smaller: 14.6 + 5.5 + 8.0 = 28.1 against 26.9 for the whole.
P75 = [round(quantile(v, 0.75), 1) for v in STAGES.values()]
assert P75 == [14.6, 5.5, 8.0] and round(sum(P75), 1) == 28.1 and round(quantile(TOTAL, 0.75), 1) == 26.9
# The medians don't add up either: 12.0 + 2.8 + 7.2 = 22.0, and the whole's is 22.9.
assert [round(quantile(v, 0.5), 1) for v in STAGES.values()] == [12.0, 2.8, 7.2] and round(quantile(TOTAL, 0.5), 1) == 22.9

still(
    "Drawn independently, the stages' 90th percentiles add up to 35.6 min; the whole order's is 31.3.",
    column(
        bars(
            ("kitchen", P90["kitchen"], f"{P90['kitchen']} min", "person"),
            ("courier's wait", P90["courier"], f"{P90['courier']} min", "clock"),
            ("road", P90["road"], f"{P90['road']} min", "phone"),
            ("sum of the three", SUM, f"{SUM} min", "file", "bad"),
            ("the whole order", WHOLE, f"{WHOLE} min", "file", "now"),
        ),
        title="90 in 100 within",
    ),
)
