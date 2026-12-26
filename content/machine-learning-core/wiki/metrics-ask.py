"""Precision and recall, each one question about the confusion matrix."""

import bisect
import random

from visuals import records, step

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


tp, fn, fp, tn = counts(0.5)
precision, recall = tp / (tp + fp), tp / (tp + fn)
f1 = 2 * precision * recall / (precision + recall)
assert (round(precision * 100, 1), round(recall * 100, 1), round(f1, 3)) == (33.9, 80.8, 0.478)
assert abs(f1 - 2 * tp / (2 * tp + fp + fn)) < 1e-12

COLS = ["listing", "sent", "approved"]  # sent: sent to a person
ROWS = [["a scam", f"{tp:,}", f"{fn:,}"], ["harmless", f"{fp:,}", f"{tn:,}"]]

step("The same four counts, for a score of 0.5 or more.", records(COLS, ROWS))
step(f"**Precision**: of the listings sent, how many are scams? {tp} of {tp + fp:,}: {precision * 100:.1f}%.", records(COLS, ROWS, focus="sent"))
step(f"**Recall**: of the scams, how many were sent? {tp} of {tp + fn:,}: {recall * 100:.1f}%.", records(COLS, ROWS, now=0))
step(f"Neither asks about the {tn:,} harmless listings that were approved. One number for both, F1, is {f1:.2f}.", records(COLS, ROWS))
