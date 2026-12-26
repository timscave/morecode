"""Calibration: of the listings the check gives a score, what share are scams? And the scores, read as chances after that."""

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


BINS = [(i / 10, (i + 1) / 10) for i in range(10)]


def in_bin(low, high):
    scams = bisect.bisect_left(SCAM_SCORES, high) - bisect.bisect_left(SCAM_SCORES, low)
    harmless = bisect.bisect_left(HARMLESS_SCORES, high) - bisect.bisect_left(HARMLESS_SCORES, low)
    return scams, scams + harmless


found = [in_bin(*b) for b in BINS]
share = [s / n for s, n in found]
assert sum(n for _, n in found) == 200_000 and sum(s for s, _ in found) == 1_000
assert found[4] == (109, 4_197) and found[8] == (170, 171)
assert [round(x * 100, 1) for x in share[4:9]] == [2.6, 10.8, 40.0, 82.0, 99.4]
assert all(a <= b for a, b in zip(share, share[1:]))  # a higher bin is more often a scam: the order of the scores is right

CENTERS = [(low + high) / 2 for low, high in BINS]


def picture(calibrated=False, now=None):
    points = [point(share[i] if calibrated else CENTERS[i], share[i], mark="now" if i == now else None) for i in range(10)]
    through = [(share[i] if calibrated else CENTERS[i], share[i]) for i in range(10)]
    return plot(("score", 0, 1), ("share that are scams", 0, 1), points=points, lines=[line(through, mark="now"), line([(0, 0), (1, 1)], name="a chance", dashed=True)])


step("Ten days, 200,000 listings, by score in ten bins. For each, the share that were scams: a score read as a chance would lie on the line.", picture())
step(f"Scored 0.4 to 0.5: {found[4][1]:,} listings, {found[4][0]} of them scams, 2.6 in 100. The score reads like 45 in 100.", picture(now=4))
step(f"Scored 0.8 to 0.9: {found[8][1]} listings, {found[8][0]} of them scams, 99 in 100. Here it reads too low.", picture(now=8))
step("Each score replaced by its bin's share: 0.4 to 0.5 now reads 0.026. The bins are in the same order, and the scores are chances.", picture(calibrated=True, now=4))
