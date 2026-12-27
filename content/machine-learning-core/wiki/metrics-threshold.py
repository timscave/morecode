"""The threshold moves: of the listings sent to a person, more are scams and fewer scams are found."""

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


THRESHOLDS = [i / 20 for i in range(2, 19)]  # 0.1 to 0.9


def measures(t):
    tp, fn, fp, tn = counts(t)
    return tp / (tp + fp) * 100, tp / (tp + fn) * 100, tp + fp


for t, (p, r, flagged) in {0.3: (5.5, 96.8, 17_532), 0.5: (33.9, 80.8, 2_383), 0.7: (91.2, 45.8, 502)}.items():
    got = measures(t)
    assert (round(got[0], 1), round(got[1], 1), got[2]) == (p, r, flagged)
assert all(measures(a)[0] <= measures(b)[0] and measures(a)[1] >= measures(b)[1] for a, b in zip(THRESHOLDS, THRESHOLDS[1:]))


def picture(t):
    p, r, _ = measures(t)
    return plot(
        ("threshold", 0, 1),
        ("share (%)", 0, 100),
        points=[point(t, p, mark="now"), point(t, r, mark="now")],
        lines=[
            line([(x, measures(x)[0]) for x in THRESHOLDS], name="precision"),
            line([(x, measures(x)[1]) for x in THRESHOLDS], name="recall"),
            line([(t, 0), (t, 100)], dashed=True),
        ],
    )


for t in (0.3, 0.5, 0.7):
    p, r, flagged = measures(t)
    step(
        f"A score of {t} or more goes to a person: {flagged:,} listings in ten days. {r:.1f}% of the scams are found, and {p:.1f}% of those sent are scams.",
        picture(t),
    )
