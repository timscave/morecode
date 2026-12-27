"""The rental check has 50 ms. Its time is features, model, rules and the rest; a typical request fits,
one in 100 does not, and a model twice as slow leaves no room."""

import math
import random

from visuals import bars, step

BUDGET = 50
# Assumed: the time of each part of a request is lognormal, with this median (ms) and spread, and the
# four are independent. The features come from the online store.
PARTS = [("features", 10, 0.30, "database"), ("model", 16, 0.22, "server"), ("rules", 3, 0.20, "shield"), ("other", 5, 0.40, "queue")]
MEDIANS = [m for _, m, _, _ in PARTS]
assert sum(MEDIANS) == 34


def draw(rng, model_median=16):
    return [(model_median if name == "model" else m) * math.exp(rng.gauss(0, s)) for name, m, s, _ in PARTS]


def percentile(values, q):
    values = sorted(values)
    return values[int(q * len(values)) - 1]


rng = random.Random(5)
requests = [draw(rng) for _ in range(100_000)]
totals = [sum(r) for r in requests]
mean, p50, p99 = sum(totals) / len(totals), percentile(totals, 0.5), percentile(totals, 0.99)
late = sum(t > BUDGET for t in totals) / len(totals)
parts_p99 = [percentile([r[i] for r in requests], 0.99) for i in range(4)]
assert (round(mean, 1), round(p50, 1), round(p99, 1)) == (35.3, 34.9, 49.9)
assert round(100 * late, 2) == 0.97  # about 1 in 100 takes longer than 50 ms
assert [round(p, 1) for p in parts_p99] == [20.1, 26.8, 4.8, 12.7]
assert round(sum(round(p, 1) for p in parts_p99), 1) == 64.4  # the parts' p99 add up to far more than the total's

# A slow request: the first of the simulation that is over its budget, parts rounded to whole ms.
slow = next(r for r in requests if sum(round(x) for x in r) > BUDGET)
SLOW = [round(x) for x in slow]
assert sum(SLOW) > BUDGET

# A model twice as slow: the typical request uses all 50 ms, and more than half of them miss it.
rng = random.Random(5)
slower = [sum(draw(rng, 32)) for _ in range(100_000)]
half = sum(t > BUDGET for t in slower) / len(slower)
assert 10 + 32 + 3 + 5 == 50 and 0.5 < half < 0.6


def picture(values, total_mark=None):
    total = sum(values)
    return bars(
        *[(name, v, f"{v} ms", icon) for (name, _, _, icon), v in zip(PARTS, values)],
        ("total", total, f"{total} ms", "clock", total_mark),
        ("budget", BUDGET, f"{BUDGET} ms", "shield"),
    )


step(
    "The rental check has **50 ms**. A typical request, each part at its usual time: 10 + 16 + 3 + 5 = 34 ms.",
    picture(MEDIANS, "now"),
)
step(
    f"One of the slow ones of 100,000 simulated requests: {' + '.join(map(str, SLOW))} = **{sum(SLOW)} ms**, over the budget.",
    picture(SLOW, "bad"),
)
step(
    "A model twice as slow, 32 ms: the typical request is 10 + 32 + 3 + 5 = **50 ms**, and more than half miss it.",
    picture([10, 32, 3, 5], "bad"),
)
