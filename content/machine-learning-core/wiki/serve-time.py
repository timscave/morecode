"""The rental check has 50 ms. Its time is the rest, features, model and rules. The check gives all that
comes before the rules 40 ms from the request arriving; a request whose model is not done by then gets a
rule instead, so the answer is on time. A model twice as slow sends about half of them to the rule."""

import math
import random

from visuals import bars, step

BUDGET, DEADLINE, FALLBACK = 50, 40, 1
# Assumed: the time of each part of a request is lognormal, with this median (ms) and spread, and the
# four are independent. The features come from the online store. The request waits for the rest, the
# features and the model, in that order, then the rules.
PARTS = [("features", 8, 0.30, "database"), ("model", 14, 0.24, "server"), ("rules", 3, 0.20, "shield"), ("other", 4, 0.40, "queue")]
MEDIANS = [m for _, m, _, _ in PARTS]
assert sum(MEDIANS) == 29


def draw(rng, model_median=14):
    return [(model_median if name == "model" else m) * math.exp(rng.gauss(0, s)) for name, m, s, _ in PARTS]


def before_rules(request):
    features, model, _, other = request
    return other + features + model


def ends(request):
    """When the answer leaves: the model's if it came by the deadline, else the rule's, then the rules."""
    return DEADLINE + FALLBACK + request[2] if before_rules(request) > DEADLINE else before_rules(request) + request[2]


def percentile(values, q):
    values = sorted(values)
    return values[int(q * len(values)) - 1]


rng = random.Random(5)
requests = [draw(rng) for _ in range(100_000)]
totals = [ends(r) for r in requests]
plain = [sum(r) for r in requests]  # with no deadline
mean, p99 = sum(totals) / len(totals), percentile(totals, 0.99)
late = [r for r in requests if before_rules(r) > DEADLINE]
parts_p99 = [percentile([r[i] for r in requests], 0.99) for i in range(4)]
assert round(100 * len(late) / len(requests), 2) == 0.97  # about 1 in 100 reaches the deadline
assert (round(mean, 1), round(p99, 1)) == (30.1, 43.2)
assert sum(t > BUDGET for t in totals) == 0  # none of 100,000 ends over 50 ms
assert sum(t > BUDGET for t in plain) == 56  # without the deadline, 56 would
assert [round(p, 1) for p in parts_p99] == [16.1, 24.5, 4.8, 10.2]
assert round(sum(round(p, 1) for p in parts_p99), 1) == 55.6  # the parts' p99 add up to more than the total's

# A late request: the first of the simulation whose model has not answered by 40 ms, rounded to whole ms.
slow = next(r for r in requests if before_rules(r) > DEADLINE)
SLOW = {name: round(x) for (name, *_), x in zip(PARTS, slow)}
WAITED = DEADLINE - SLOW["other"] - SLOW["features"]  # the model's time until the check stops waiting
END = DEADLINE + FALLBACK + SLOW["rules"]
assert WAITED < round(slow[1]) and END <= BUDGET

# A model twice as slow: a typical request has the model's answer only at the deadline, and more than
# half of them are sent to the rule. With no deadline a fifth would be over 50 ms.
rng = random.Random(5)
slower = [draw(rng, 28) for _ in range(100_000)]
half = sum(before_rules(r) > DEADLINE for r in slower) / len(slower)
assert 4 + 8 + 28 == DEADLINE and round(100 * half) == 54
assert sum(ends(r) > BUDGET for r in slower) == 0 and round(100 * sum(sum(r) > BUDGET for r in slower) / len(slower)) == 22


def picture(values, total, total_mark=None, notes=None):
    notes = notes or {}
    return bars(
        *[(name, v, notes.get(name, f"{v} ms"), icon) for (name, _, _, icon), v in zip(PARTS, values)],
        ("total", total, f"{total} ms", "clock", total_mark),
        ("budget", BUDGET, f"{BUDGET} ms", "shield"),
    )


step(
    "The rental check has **50 ms**. A typical request, each part at its usual time: 4 + 8 + 14 + 3 = 29 ms.",
    picture(MEDIANS, 29, "now"),
)
step(
    f"A late one: {SLOW['other']} ms of the rest, {SLOW['features']} of features, {WAITED} with no answer from the model. At **{DEADLINE} ms** the fallback answers in {FALLBACK} ms, then the usual rules: **{END} ms**.",
    picture(
        [SLOW["features"], WAITED, FALLBACK + SLOW["rules"], SLOW["other"]],
        END,
        "now",
        {"rules": f"{FALLBACK} + {SLOW['rules']} ms"},
    ),
)
step(
    "A model twice as slow, 28 ms: a typical request has its answer just at 40 ms, and **54 in 100** go to the fallback.",
    picture([8, 28, 3, 4], 43, "now"),
)
