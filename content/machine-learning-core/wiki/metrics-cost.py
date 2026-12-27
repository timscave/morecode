"""The threshold from what each mistake costs: a scam that gets through, and a look at every listing sent. Chosen on one ten days, measured on the next."""

import bisect
import random

from visuals import line, plot, point, step

SCAMS, HARMLESS = 1_000, 199_000  # ten days of Cranklet's listings: 200,000, of which 1 in 200 is a scam


def ten_days(seed):
    """What the scam check scores, from 0 to 1, to three decimals: made up, with the scams scoring high and the harmless low."""
    rng = random.Random(seed)
    return (
        sorted(round(rng.betavariate(4, 2), 3) for _ in range(SCAMS)),
        sorted(round(rng.betavariate(1, 7), 3) for _ in range(HARMLESS)),
    )


FIRST, NEXT = ten_days(11), ten_days(12)  # the first ten days of the lesson, and ten more days of the same kind of listings


def counts(days, t):
    """(TP, FN, FP, TN) of a check that sends every listing with a score of t or more to a person."""
    scam_scores, harmless_scores = days
    caught = SCAMS - bisect.bisect_left(scam_scores, t)
    flagged = HARMLESS - bisect.bisect_left(harmless_scores, t)
    return caught, SCAMS - caught, flagged, HARMLESS - flagged


assert counts(FIRST, 0.5) == (808, 192, 1_575, 197_425)  # the numbers every picture of this lesson goes on with


MISS, LOOK = 100, 2  # assumed: a scam that gets through costs €100 (a refund and a lost buyer), each listing a person looks at €2
THRESHOLDS = [i / 50 for i in range(1, 50)]  # 0.02 to 0.98


def cost(days, t, miss=MISS):
    """What ten days cost, in thousands of euros, with a threshold of t: every listing sent is looked at, scam or not."""
    tp, fn, fp, _ = counts(days, t)
    return (miss * fn + LOOK * (tp + fp)) / 1000


def choose(days, miss=MISS):
    return min(THRESHOLDS, key=lambda t: cost(days, t, miss))


best = choose(FIRST)  # chosen on the first ten days
assert best == 0.42 and round(cost(FIRST, 0.5), 1) == 24.0 and round(cost(FIRST, best), 1) == 20.3
assert 192 * MISS + (808 + 1_575) * LOOK == 23_966  # at 0.5: 192 misses and 2,383 listings looked at
nothing, everything = MISS * SCAMS / 1000, LOOK * (SCAMS + HARMLESS) / 1000  # sending no listing to a person, and sending all of them
assert (nothing, everything) == (100, 400)

# On the next ten days, the threshold chosen on the first ten costs about the same as the lowest there.
assert round(cost(NEXT, best), 1) == 20.2 and choose(NEXT) == best and round(cost(NEXT, 0.5), 1) == 23.6

# With each miss costing €500, the best threshold moves down.
best_more = choose(FIRST, 500)
assert best_more == 0.34 and round(cost(FIRST, best_more, 500), 1) == 51.0 and round(cost(FIRST, best, 500), 1) == 58.7
assert round(cost(NEXT, best_more, 500), 1) == 48.6 and round(cost(NEXT, best, 500), 1) == 57.4


# A listing is worth sending to a person when its chance of being a scam is above LOOK / MISS, 2 in 100: approving it
# loses its chance times MISS, and sending it costs LOOK whether it is a scam or not.
# On the first ten days, the listings scored 0.4 to 0.5 are scams 2.6 times in 100 and those scored 0.3 to 0.4 only 0.5 times.
def scam_share(low, high):
    scams = sum(low <= s < high for s in FIRST[0])
    return scams / (scams + sum(low <= h < high for h in FIRST[1]))


assert round(LOOK / MISS * 100, 1) == 2.0 and round(LOOK / 500 * 100, 1) == 0.4
assert (round(scam_share(0.3, 0.4) * 100, 1), round(scam_share(0.4, 0.5) * 100, 1)) == (0.5, 2.6)
assert scam_share(0.3, 0.4) < LOOK / MISS < scam_share(0.4, 0.5) and scam_share(0.2, 0.3) < LOOK / 500 < scam_share(0.3, 0.4)


def picture(miss, t, days, mark="now"):
    return plot(
        ("threshold", 0, 1),
        ("cost (€ thousand)", 0, 100),
        points=[point(t, cost(days, t, miss), label=f"{t}", mark=mark)],
        lines=[line([(x, cost(days, x, miss)) for x in THRESHOLDS], name=f"€{miss}")],
    )


tp, fn, fp, _ = counts(FIRST, 0.5)
step(
    f"First ten days, 0.5 or more to a person: {fn} scams get through at €{MISS}, {tp + fp:,} listings are looked at at €{LOOK}. Total €{cost(FIRST, 0.5):.1f}k.",
    picture(MISS, 0.5, FIRST),
)
step(
    f"The lowest cost is at {best}: €{cost(FIRST, best):.1f}k. Sending nothing costs €{nothing:.0f}k, sending everything €{everything:.0f}k.",
    picture(MISS, best, FIRST, "done"),
)
step(
    f"On the next ten days, the threshold {best} chosen on the first costs €{cost(NEXT, best):.1f}k, the number to expect.",
    picture(MISS, best, NEXT, "done"),
)
step(
    f"With a miss at €500, the first days choose {best_more}. The next ten cost €{cost(NEXT, best_more, 500):.1f}k there, against €{cost(NEXT, best, 500):.1f}k at {best}.",
    picture(500, best_more, NEXT, "done"),
)
