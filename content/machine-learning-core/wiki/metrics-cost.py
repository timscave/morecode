"""The threshold from what each mistake costs: a scam that gets through, against a harmless listing sent to a person."""

import bisect
import random

from visuals import line, plot, point, step

SCAMS, HARMLESS = 1_000, 199_000  # ten days of Cranklet's listings: 200,000, of which 1 in 200 is a scam
rng = random.Random(11)
# What the scam check scores, from 0 to 1, to three decimals: made up, with the scams scoring high and the harmless low.
SCAM_SCORES = sorted(round(rng.betavariate(4, 2), 3) for _ in range(SCAMS))
HARMLESS_SCORES = sorted(round(rng.betavariate(1, 7), 3) for _ in range(HARMLESS))


def counts(t, more=1):
    """(TP, FN, FP, TN) of a check that sends every listing with a score of t or more to a person.
    `more` times as many harmless listings, with the same scores, make the harmless counts `more` times as big."""
    caught = SCAMS - bisect.bisect_left(SCAM_SCORES, t)
    flagged = HARMLESS - bisect.bisect_left(HARMLESS_SCORES, t)
    return caught, SCAMS - caught, flagged * more, (HARMLESS - flagged) * more


assert counts(0.5) == (808, 192, 1_575, 197_425)  # the numbers every picture of this lesson goes on with


MISS, LOOK = 100, 2  # assumed: a scam that gets through costs €100 (a refund and a lost buyer), a listing a person looks at €2
THRESHOLDS = [i / 50 for i in range(1, 50)]  # 0.02 to 0.98


def cost(t, miss=MISS):
    """What ten days cost, in thousands of euros, with a threshold of t."""
    _, fn, fp, _ = counts(t)
    return (miss * fn + LOOK * fp) / 1000


best = min(THRESHOLDS, key=cost)
assert best == 0.42 and round(cost(0.5), 1) == 22.4 and round(cost(best), 1) == 18.5
nothing, everything = MISS * SCAMS / 1000, LOOK * HARMLESS / 1000  # sending no listing to a person, and sending all of them
assert (nothing, everything) == (100, 398)

# With each miss costing €500, the best threshold moves down.
best_more = min(THRESHOLDS, key=lambda t: cost(t, 500))
assert best_more == 0.3 and round(cost(best_more, 500), 1) == 49.1 and round(cost(best, 500), 1) == 56.9

# A listing is worth sending to a person when its chance of being a scam is above LOOK / (LOOK + MISS), 2 in 100.
# The listings scored 0.4 to 0.5 are scams 2.6 times in 100, and those scored 0.3 to 0.4 only 0.5 times: the lowest cost is at 0.42.
def scam_share(low, high):
    scams = sum(low <= s < high for s in SCAM_SCORES)
    return scams / (scams + sum(low <= h < high for h in HARMLESS_SCORES))


assert round(LOOK / (LOOK + MISS) * 100, 1) == 2.0 and round(LOOK / (LOOK + 500) * 100, 1) == 0.4
assert (round(scam_share(0.3, 0.4) * 100, 1), round(scam_share(0.4, 0.5) * 100, 1)) == (0.5, 2.6)
assert scam_share(0.3, 0.4) < LOOK / (LOOK + MISS) < scam_share(0.4, 0.5) and scam_share(0.2, 0.3) < LOOK / (LOOK + 500) < scam_share(0.3, 0.4)


def picture(miss, t, mark="now"):
    return plot(
        ("threshold", 0, 1),
        ("cost (€ thousand)", 0, 100),
        points=[point(t, cost(t, miss), label=f"{t}", mark=mark)],
        lines=[line([(x, cost(x, miss)) for x in THRESHOLDS], name=f"€{miss}")],
    )


step(
    f"Ten days, a score of 0.5 or more to a person: {counts(0.5)[1]} scams get through, €{MISS} each, and {counts(0.5)[2]:,} listings are looked at, €{LOOK} each. Total €{cost(0.5):.1f}k.",
    picture(MISS, 0.5),
)
step(
    f"The lowest cost is at {best}: €{cost(best):.1f}k. Sending nothing to a person costs €{nothing:.0f}k, and sending everything €{everything:.0f}k.",
    picture(MISS, best, "done"),
)
step(
    f"If a scam that gets through cost €500, the lowest point moves to {best_more}: €{cost(best_more, 500):.1f}k against €{cost(best, 500):.1f}k at {best}.",
    picture(500, best_more, "done"),
)
