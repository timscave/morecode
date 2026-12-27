"""The three answers of Paywren's model on day 7: accept below a chance of 2 in 92, question below 18 in 28, refuse
above. How many payments and frauds each gets, and what each costs."""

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

DAY7 = a_day(random.Random(SEED + 2000))  # day 7: neither trained on nor used to choose anything

got = {name: [0, 0] for name in ("accept", "question", "refuse")}  # good payments and frauds, by answer
for x, fraud in DAY7:
    got[answer(chance(x))][fraud] += 1
assert got == {"accept": [199_100, 48], "question": [693, 71], "refuse": [7, 81]}
COST = {
    "accept": MISS * got["accept"][1],
    "question": ASK_FRAUD * got["question"][1] + ASK_GOOD * got["question"][0],
    "refuse": TURNED_AWAY * got["refuse"][0],
}
assert COST == {"accept": 4_800, "question": 2_096, "refuse": 140} and sum(COST.values()) == 7_036
assert round(100 * 81 / 88) == 92 and round(100 * 81 / 200) == 40  # the refusals' precision and recall

still(
    "Day 7: the question takes 764 payments with 71 frauds, and 81 of the 88 refused are frauds.",
    column(
        records(
            ["answer", "payments", "frauds", "cost"],
            [[name, f"{sum(got[name]):,}", got[name][1], f"€{COST[name]:,}"] for name in got] + [["all", f"{DAY:,}", FRAUDS, f"€{sum(COST.values()):,}"]],
            focus="cost",
            now=3,
        ),
        title="Three answers, day 7",
    ),
)
