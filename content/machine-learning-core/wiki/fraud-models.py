"""Four ways to answer Paywren's payments, and what each costs on day 7: accept all, a rule written by hand, and a
logistic regression trained on days 1 to 5 with two answers and with three. Over 100 seeds, the costs a day are usual."""

import math
import random

from visuals import bars, column, still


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


def rule(x):
    """Refuse a new device from another country, for at least twice the card's usual amount. Accept the rest."""
    doublings, _, new_device, abroad = x
    return "refuse" if new_device and abroad and doublings >= 1 else "accept"


def cost(decide):
    total = 0
    for x, fraud in DAY7:
        said = decide(x)
        if said == "accept":
            total += MISS * fraud
        elif said == "question":
            total += ASK_FRAUD if fraud else ASK_GOOD
        else:
            total += 0 if fraud else TURNED_AWAY
    return total


everything = cost(lambda x: "accept")
by_rule = cost(rule)
two = cost(lambda x: "accept" if chance(x) < REFUSE_ALONE else "refuse")
three = cost(lambda x: answer(chance(x)))
assert (everything, by_rule, two, three) == (20_000, 16_780, 9_640, 7_036)
assert everything - by_rule == 3_220 and everything - three == 12_964

# Seeds 0 to 99, each its own training days and day 7, as above: the cost of day 7 at the 25th, 50th and 75th
# percentile. Seed 32 is shown, a usual one.
USUAL = {"rule": (16_460, 16_810, 17_300), "two": (9_420, 9_930, 10_420), "three": (6_526, 7_001, 7_490)}
for name, shown in (("rule", by_rule), ("two", two), ("three", three)):
    low, _, high = USUAL[name]
    assert low <= shown <= high

still(
    f"Day 7: accept all €{everything:,}, the rule €{by_rule:,}, the model €{two:,} with two answers, €{three:,} with three.",
    column(
        bars(
            ("accept all", everything, f"€{everything:,}", "file"),
            ("a rule", by_rule, f"€{by_rule:,}", "shield"),
            ("model, 2 answers", two, f"€{two:,}", "server"),
            ("model, 3 answers", three, f"€{three:,}", "server", "now"),
        ),
        title="Cost of day 7",
    ),
)
