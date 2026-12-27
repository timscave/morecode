"""The model learns from every fraud and 1 good payment in 100, so what it says, q, is too high. Corrected back, it is
the chance p for a real payment; on day 6, which it was not trained on, the frauds it expects in each answer are
close to those there were."""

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

P58213 = (1.0, 1, 1, 0)  # €84 on a card whose usual is €42, one payment in the ten minutes before, a new device, same country
q, p = sampled(P58213), chance(P58213)
assert (round(q, 3), round(p, 3), answer(p)) == (0.724, 0.026, "question")


def back(q):
    return q / (q + KEEP * (1 - q))


def forth(p):
    """The q that corrects back to p."""
    return KEEP * p / (1 - p + KEEP * p)


assert round(back(0.5), 3) == 0.010
assert (round(forth(ASK_FROM), 2), round(forth(REFUSE_FROM), 4)) == (0.69, 0.9945)  # where the answers change
ROWS = [["0.50", "0.010", "—"], ["0.69", "0.022", "question from"], [f"{q:.3f}", f"{p:.3f}", "P-58213"], ["0.9945", "0.644", "refuse from"]]
assert all(f"{back(float(a)):.3f}" == b for a, b, _ in ROWS)  # a reader who puts a printed q into the formula gets the printed p

DAY6 = a_day(random.Random(SEED + 1000))  # day 6: not trained on, used only for this check
expected = {name: 0.0 for name in ("accept", "question", "refuse")}
found = {name: 0 for name in expected}
for x, fraud in DAY6:
    said = answer(chance(x))
    expected[said] += chance(x)
    found[said] += fraud
expected = {name: round(n) for name, n in expected.items()}
assert expected == {"accept": 48, "question": 67, "refuse": 79} and found == {"accept": 52, "question": 70, "refuse": 78}

still(
    "Trained on 1 good payment in 100, it says 0.724 for P-58213: 0.026 corrected back. Day 6 checks.",
    column(
        records(
            ["q, sample", "p, real", "where"],
            ROWS,
            now=2,
        ),
        title="Corrected back",
    ),
    column(
        records(
            ["day 6", "expected", "frauds"],
            [[name, expected[name], found[name]] for name in expected],
            focus="frauds",
        ),
        title="Checked on day 6",
    ),
)
