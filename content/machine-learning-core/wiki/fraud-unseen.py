"""A refused payment never gets a dispute, so nobody learns whether it was fraud. Paywren lets 1 refused payment in 20
through at random, and pays for it: the frauds among them are paid back, the good payers among them are kept."""

import math
import random

from visuals import column, records, still


# Paywren's made-up payments. A day has 200,000 card payments, 1 in 1,000 a fraud: 200. A payment's
# four features: doublings of the amount above the card's usual (1 is twice it), payments of the card
# in the ten minutes before, a device new to the card (0 or 1), a card country that isn't the
# connection's (0 or 1). How frauds and good payments differ is made up.
DAY, FRAUDS = 200_000, 200
KEEP = 100  # training keeps every fraud and 1 good payment in 100
SEED = 32  # a typical one of the seeds 0 to 99, below


def payment(rng, fraud):
    doublings = rng.gauss(2.2, 1.2) if fraud else rng.gauss(0, 1)
    recent = 0
    while rng.random() < (0.6 if fraud else 0.05):
        recent += 1
    recent = min(recent, 9)
    new_device = rng.random() < (0.7 if fraud else 0.08)
    abroad = rng.random() < (0.45 if fraud else 0.04)
    return (round(doublings, 1), recent, int(new_device), int(abroad))


def a_day(rng):
    """(features, fraud) for each payment of one day."""
    return [(payment(rng, True), 1) for _ in range(FRAUDS)] + [(payment(rng, False), 0) for _ in range(DAY - FRAUDS)]


def training(rng):
    """Days 1 to 5, whose labels are in: their 1,000 frauds, and 9,990 of their 999,000 good payments (1 in 100). Drawing
    9,990 good payments is the same as keeping 1 in 100 of them at random."""
    return [(payment(rng, True), 1) for _ in range(5 * FRAUDS)] + [(payment(rng, False), 0) for _ in range(5 * (DAY - FRAUDS) // KEEP)]


def fit(rows):
    """Logistic regression by Newton's method: the bias, then a weight for each feature."""
    k = 5
    w = [0.0] * k
    for _ in range(30):
        g = [0.0] * k
        h = [[0.0] * k for _ in range(k)]
        for x, y in rows:
            v = (1.0, *x)
            p = 1 / (1 + math.exp(-sum(a * b for a, b in zip(w, v))))
            r, s = p - y, p * (1 - p)
            for i in range(k):
                g[i] += r * v[i]
                for j in range(i, k):
                    h[i][j] += s * v[i] * v[j]
        a = [[h[min(i, j)][max(i, j)] for j in range(k)] + [g[i]] for i in range(k)]
        for i in range(k):  # solve h · step = g
            top = max(range(i, k), key=lambda r: abs(a[r][i]))
            a[i], a[top] = a[top], a[i]
            for r in range(i + 1, k):
                f = a[r][i] / a[i][i]
                a[r] = [x - f * y for x, y in zip(a[r], a[i])]
        step = [0.0] * k
        for i in reversed(range(k)):
            step[i] = (a[i][k] - sum(a[i][j] * step[j] for j in range(i + 1, k))) / a[i][i]
        w = [x - d for x, d in zip(w, step)]
        if sum(abs(d) for d in step) < 1e-9:
            break
    return w


W = fit(training(random.Random(SEED)))


def sampled(x):
    """What the model trained on the sample says: q."""
    return 1 / (1 + math.exp(-(W[0] + sum(a * b for a, b in zip(W[1:], x)))))


def chance(x):
    """The chance of fraud for a real payment, corrected back: p = q / (q + 100 (1 − q))."""
    q = sampled(x)
    return round(q / (q + KEEP * (1 - q)), 6)


# Assumed costs, in euros: a fraud accepted is paid back with a fee; a good payer refused is a lost sale and maybe a lost
# customer; at a question a good payer gives up with a chance of 0.1 (2 = 20 × 0.1), and a fraudster gets through with a
# chance of 0.1 (10 = 100 × 0.1).
MISS, TURNED_AWAY, ASK_GOOD, ASK_FRAUD = 100, 20, 2, 10
ASK_FROM = ASK_GOOD / (MISS - ASK_FRAUD + ASK_GOOD)  # 100p = 10p + 2(1 − p): 2 / 92
REFUSE_FROM = (TURNED_AWAY - ASK_GOOD) / (TURNED_AWAY - ASK_GOOD + ASK_FRAUD)  # 10p + 2(1 − p) = 20(1 − p): 18 / 28
REFUSE_ALONE = TURNED_AWAY / (MISS + TURNED_AWAY)  # with no question: 100p = 20(1 − p), 1 in 6


def answer(p):
    return "accept" if p < ASK_FROM else "question" if p < REFUSE_FROM else "refuse"

DAY7 = a_day(random.Random(SEED + 2000))  # day 7: a usual day
refused = [fraud for x, fraud in DAY7 if answer(chance(x)) == "refuse"]
frauds, good = sum(refused), len(refused) - sum(refused)
assert (len(refused), frauds, good) == (88, 81, 7)

SHARE = 20  # each refused payment is let through with a chance of 1/20 = 0.05
paid_back = MISS * frauds / SHARE  # 4.05 frauds a day
kept = TURNED_AWAY * good / SHARE  # 0.35 good payers a day who are no longer turned away
a_day_cost = paid_back - kept
assert (len(refused) / SHARE, paid_back, kept, a_day_cost, round(365 * a_day_cost)) == (4.4, 405, 7, 398, 145_270)

still(
    "Day 7 refuses 88. Each let through with a chance of 0.05: 4.4 a day, €405 of fraud, €7 of sales.",
    column(
        records(
            ["refused", "a day"],
            [
                ["all", len(refused)],
                ["let through", f"{len(refused) / SHARE:.1f}"],
                ["frauds paid", f"€{paid_back:.0f}"],
                ["sales kept", f"−€{kept:.0f}"],
                ["cost a day", f"€{a_day_cost:.0f}"],
                ["cost a year", f"€{round(365 * a_day_cost):,}"],
            ],
            now=4,
        ),
        title="A chance of 0.05",
        note="Each one let through stands for 20 refused payments in training.",
    ),
)
