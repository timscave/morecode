"""The 200,000 listings counted into the four boxes of a confusion matrix, for a check that sends a score of 0.5 or more to a person."""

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
assert tp + fn == SCAMS and fp + tn == HARMLESS

COLS = ["listing", "sent", "approved"]  # sent: sent to a person


def picture(shown, now=None, focus=None):
    """The four counts, each 0 until it has been counted."""
    count = {"tp": tp, "fn": fn, "fp": fp, "tn": tn}
    show = lambda box: f"{count[box]:,}" if box in shown else "0"  # noqa: E731
    return records(COLS, [["a scam", show("tp"), show("fn")], ["harmless", show("fp"), show("tn")]], focus=focus, now=now)


step("Each listing is a scam or harmless, and the check sends it to a person or approves it. Four boxes count the pairs.", picture(set()))
step(f"A scam that was sent: a **true positive**, TP. {tp} of the 1,000 scams.", picture({"tp"}, now=0, focus="sent"))
step(f"A scam that was approved: a **false negative**, FN. {fn} of the 1,000 got through.", picture({"tp", "fn"}, now=0, focus="approved"))
step(f"A harmless listing that was sent: a **false positive**, FP. {fp:,} of the 199,000.", picture({"tp", "fn", "fp"}, now=1, focus="sent"))
step(f"A harmless listing that was approved: a **true negative**, TN. {tn:,} of the 199,000. In all, 200,000.", picture({"tp", "fn", "fp", "tn"}, now=1, focus="approved"))
