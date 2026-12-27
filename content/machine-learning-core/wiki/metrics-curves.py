"""The ROC curve and the precision-recall curve of the same scam check."""

import bisect
import random

from visuals import column, line, plot, point, still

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


def auc_of(scam_scores, harmless_scores, more=1):
    """The chance that a scam scores higher than a harmless listing, a tie counting half: every pair, counted from the sorted scores."""
    wins = 0.0
    for s in scam_scores:
        below = bisect.bisect_left(harmless_scores, s)
        equal = bisect.bisect_right(harmless_scores, s) - below
        wins += more * (below + equal / 2)
    return wins / (len(scam_scores) * len(harmless_scores) * more)


def auc(more=1):
    return auc_of(SCAM_SCORES, HARMLESS_SCORES, more)


def average_precision(more=1):
    """The mean of the precision at each threshold, weighted by the recall that threshold adds (scikit-learn's definition)."""
    total, last_recall = 0.0, 0.0
    for t in sorted(set(SCAM_SCORES), reverse=True):  # a threshold at every score a scam has
        tp, _, fp, _ = counts(t, more)
        total += (tp / SCAMS - last_recall) * tp / (tp + fp)
        last_recall = tp / SCAMS
    return total


# Counting from the sorted scores agrees with counting every pair, on a part small enough to count one by one.
few_scams, few_harmless = SCAM_SCORES[::10], HARMLESS_SCORES[::200]  # 100 scams, 995 harmless listings
pairs = sum((s > h) + (s == h) / 2 for s in few_scams for h in few_harmless) / (len(few_scams) * len(few_harmless))
assert abs(pairs - auc_of(few_scams, few_harmless)) < 1e-12
assert round(auc(), 3) == 0.989 and abs(auc(10) - auc()) < 1e-12


def rates(t, more=1):
    tp, fn, fp, tn = counts(t, more)
    return fp / (fp + tn), tp / SCAMS, tp / (tp + fp) if tp + fp else 1.0  # false positive rate, recall, precision


def accuracy(t, more=1):
    tp, fn, fp, tn = counts(t, more)
    return (tp + tn) / (SCAMS + HARMLESS * more)


GRID = [i / 50 for i in range(51)]
ROC = sorted({(round(rates(t)[0], 4), round(rates(t)[1], 3)) for t in GRID})
PR = sorted({(round(rates(t)[1], 3), round(rates(t)[2], 3)) for t in GRID if counts(t)[0] + counts(t)[2]})
MARKED = (0.3, 0.5, 0.7)
assert [round(rates(t)[0] * 100, 1) for t in MARKED] == [8.3, 0.8, 0.0]
assert rates(0.5, 10)[:2] == rates(0.5)[:2]  # the false positive rate and the recall do not see how many harmless listings there are
assert [round(rates(0.5, m)[2] * 100, 1) for m in (1, 10)] == [33.9, 4.9]  # the precision does
assert [round(accuracy(0.5, m) * 100, 1) for m in (1, 10)] == [99.1, 99.2]
assert [round(average_precision(m), 3) for m in (1, 10)] == [0.72, 0.499]
never = [round(HARMLESS * m / (SCAMS + HARMLESS * m) * 100, 2) for m in (1, 10)]
assert never == [99.5, 99.95]


roc_marks = [point(rates(t)[0], rates(t)[1], label="0.5" if t == 0.5 else None, mark="now") for t in MARKED]
pr_marks = [point(rates(t)[1], rates(t)[2], label="0.5" if t == 0.5 else None, mark="now") for t in MARKED]

still(
    f"First ten days, rings at 0.3, 0.5 and 0.7. The ROC curve hugs its corner (AUC {auc():.3f}); the other plots precision against recall.",
    column(
        plot(
            ("false positive rate", 0, 1),
            ("recall", 0, 1),
            points=roc_marks,
            lines=[line(ROC, mark="now"), line([(0, 0), (1, 1)], name="chance", dashed=True)],
        ),
        title="ROC curve",
    ),
    column(
        plot(
            ("recall", 0, 1),
            ("precision", 0, 1),
            points=pr_marks,
            lines=[line(PR, mark="now"), line([(0, SCAMS / (SCAMS + HARMLESS)), (1, SCAMS / (SCAMS + HARMLESS))], dashed=True)],
        ),
        title="Precision-recall curve",
    ),
)
