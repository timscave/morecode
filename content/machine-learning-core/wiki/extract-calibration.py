"""A model's own score of a field is too sure. Calibrated on the checked fields of month 1, the scores say how often
fields are wrong on month 2. The fields and the model are made up."""

import math
import random

from visuals import column, line, plot, point, still

# Tallyford's made-up fields. Each has a true chance of being wrong between 1 in 100,000 and 1 in 10; the model's own
# score of being wrong is far smaller (too sure), with some noise. Months 1 and 2: 2,000 checked invoices each, 12
# fields an invoice. Bins of the score (half a power of ten wide) are learned on month 1 and used on month 2.
FIELDS, SEED = 24_000, 9  # a typical seed. Over seeds 0 to 39, on month 2: the model scores 99.3% to 99.5% of fields
# under 0.5% wrong, and those are wrong 0.92% to 1.17% of the time (median 1.05%); after calibration 69% to 70% of
# fields are filled in 29 seeds and 59% to 60% in 11 (a bin that falls just over 0.5% on month 1), wrong 0.02% to 0.15%
# of the time (median 0.10%).
FILL = 0.005  # a field is filled when its chance of being wrong is under 0.5 in 100: p ≥ 0.995


def month(rng):
    found = []
    for _ in range(FIELDS):
        wrong = 10 ** rng.uniform(-5, -1)
        said = min(0.5, 0.08 * wrong**1.3 * math.exp(rng.gauss(0, 0.4)))
        found.append((said, rng.random() < wrong))
    return found


def bin_of(said):
    return math.floor(2 * math.log10(said))


def bins(rows):
    count, wrong, total = {}, {}, {}
    for said, bad in rows:
        b = bin_of(said)
        count[b] = count.get(b, 0) + 1
        wrong[b] = wrong.get(b, 0) + bad
        total[b] = total.get(b, 0) + said
    return count, wrong, total


def calibrate(first, second):
    count, wrong, _ = bins(first)
    learned = {b: wrong[b] / count[b] for b in count}
    raw = [bad for said, bad in second if said < FILL]
    kept = [bad for said, bad in second if learned.get(bin_of(said), 1) < FILL]
    c2, w2, t2 = bins(second)
    shown = [b for b in sorted(c2) if c2[b] >= 300 and count.get(b, 0) >= 300 and w2[b] + wrong[b] > 0]
    said = [round(100 * t2[b] / c2[b], 3) for b in shown]
    true = [round(100 * w2[b] / c2[b], 3) for b in shown]
    after = [round(100 * learned[b], 3) for b in shown]
    return said, true, after, (len(raw) / len(second), sum(raw) / len(raw), len(kept) / len(second), sum(kept) / len(kept))


rng = random.Random(SEED)
MONTH1, MONTH2 = month(rng), month(rng)
SAID, TRUE, AFTER, (raw_share, raw_wrong, kept_share, kept_wrong) = calibrate(MONTH1, MONTH2)
assert (round(100 * raw_share, 1), round(100 * raw_wrong, 2)) == (99.4, 1.05)
assert (round(100 * kept_share), round(100 * kept_wrong, 2)) == (69, 0.10)


def picture(said, true):
    return plot(
        ("chance wrong (%)", 0, 10),
        ("share wrong (%)", 0, 10),
        points=[point(x, y) for x, y in zip(said, true)],
        lines=[line([(0, 0), (10, 10)], name="as said", dashed=True), line([(0.5, 0), (0.5, 10)], name="fill below")],
        equal=True,
    )


assert len(SAID) == 9  # the bins with a wrong field in either month; those below had none
# A zoom on 0 to 1% beside it: the bands month 1 puts under 0.5 are filled; one of them is wrong 0.58% on month 2,
# and all that is filled together 0.10%.
NEAR = [(x, y) for x, y in zip(AFTER, TRUE) if x <= 1 and y <= 1]
assert len(NEAR) == 5 and all(x < 100 * FILL for x, _ in NEAR)
still(
    "A dot is a band of scores. Own score: 99.4% filled, 1.05% wrong; calibrated: 69%, 0.10% wrong.",
    column(picture(SAID, TRUE), title="Its own score, month 2 (0 to 10%)"),
    column(
        plot(
            ("chance wrong (%)", 0, 1),
            ("share wrong (%)", 0, 1),
            points=[point(x, y) for x, y in NEAR],
            lines=[line([(0, 0), (1, 1)], dashed=True), line([(0.5, 0), (0.5, 1)], name="fill below")],
            equal=True,
        ),
        title="Calibrated on month 1: zoom, 0 to 1%",
    ),
)
