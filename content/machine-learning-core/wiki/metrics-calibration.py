"""Calibration: of the listings the check gives a score, what share are scams? And the scores, read as chances after that."""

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


FIRST, NEXT = ten_days(11), ten_days(12)  # the first ten days of the lesson, where the bins are learned, and ten more, where they are tried
BINS = [(i / 10, (i + 1) / 10) for i in range(10)]


def in_bin(days, low, high):
    scam_scores, harmless_scores = days
    scams = bisect.bisect_left(scam_scores, high) - bisect.bisect_left(scam_scores, low)
    harmless = bisect.bisect_left(harmless_scores, high) - bisect.bisect_left(harmless_scores, low)
    return scams, scams + harmless


found = [in_bin(FIRST, *b) for b in BINS]
share = [s / n for s, n in found]  # learned on the first ten days: what each bin's score is replaced by
assert sum(n for _, n in found) == 200_000 and sum(s for s, _ in found) == 1_000
assert found[4] == (109, 4_197) and found[8] == (170, 171)
assert [round(x * 100, 1) for x in share[4:9]] == [2.6, 10.8, 40.0, 82.0, 99.4]
assert all(a <= b for a, b in zip(share, share[1:]))  # a higher bin is more often a scam: the order of the scores is right

# The next ten days: of the listings of each bin, what share were scams? Replaced scores read near these, not exactly.
later = [in_bin(NEXT, *b) for b in BINS]
after = [s / n for s, n in later]
assert [round(x * 100, 1) for x in after[4:9]] == [2.5, 11.0, 40.3, 81.6, 98.2]
assert all(abs(a - b) < 0.02 for a, b in zip(share, after)) and share != after

CENTERS = [(low + high) / 2 for low, high in BINS]


def picture(calibrated=False, now=None):
    if calibrated:  # across: the share learned on the first ten days, up: the share of the next ten days
        points = [point(share[i], after[i], mark="now" if i == now else None) for i in range(10)]
        through = [(share[i], after[i]) for i in range(10)]
    else:  # across: the score, up: the share of the first ten days that were scams
        points = [point(CENTERS[i], share[i], mark="now" if i == now else None) for i in range(10)]
        through = [(CENTERS[i], share[i]) for i in range(10)]
    return plot(("score", 0, 1), ("share that are scams", 0, 1), points=points, lines=[line(through, mark="now"), line([(0, 0), (1, 1)], name="a chance", dashed=True)])


step("First ten days, 200,000 listings, by score in ten bins. For each, the share that were scams: a score read as a chance would lie on the line.", picture())
step(f"Scored 0.4 to 0.5: {found[4][1]:,} listings, {found[4][0]} of them scams, 2.6 in 100. The score reads like 45 in 100.", picture(now=4))
step(f"Scored 0.8 to 0.9: {found[8][1]} listings, {found[8][0]} of them scams, 99 in 100. Here it reads too low.", picture(now=8))
step(f"Scores replaced by their bin's share, learned on the first days. On the next ten days they lie near the line: 0.4 to 0.5 reads 0.026, and {after[4] * 100:.1f} in 100 were scams.", picture(calibrated=True, now=4))
