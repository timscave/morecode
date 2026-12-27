"""Ten days of listings, 1 scam in 200: a check that never says scam is right 99.5% of the time, and the real one less."""

import bisect
import random

from visuals import bars, step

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


LISTINGS = SCAMS + HARMLESS
tp, fn, fp, tn = counts(0.5)
never_right = HARMLESS
real_right = tp + tn
assert LISTINGS == 200_000 and never_right / LISTINGS == 0.995
assert real_right == 198_233 and round(real_right / LISTINGS * 100, 1) == 99.1
assert real_right < never_right  # at a score of 0.5, accuracy puts the check that finds nothing first

step(
    "Ten days: 200,000 listings, 1,000 scams. A check that approves every listing is right on 199,000: 99.5%. It finds no scam.",
    bars(("right", never_right, f"{never_right:,}", None, "done"), ("wrong", SCAMS, f"{SCAMS:,}", None, "bad")),
)
step(
    f"The real check, sending a score of 0.5 or more to a person, is right on {real_right:,}: 99.1%. It finds {tp} of the 1,000 scams.",
    bars(("right", real_right, f"{real_right:,}", None, "done"), ("wrong", fn + fp, f"{fn + fp:,}", None, "bad")),
)
