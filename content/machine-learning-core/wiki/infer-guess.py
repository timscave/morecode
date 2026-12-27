"""Speculative decoding: a small model guesses 5 tokens, the large one scores all 5 in one pass,
and each guess is kept by the rule of "Fast Inference from Transformers via Speculative Decoding"
(2023): kept if the large model's share p is at least the small one's q, else kept with chance
p ÷ q; at the first guess not kept, the large model draws a token of its own from what is left
(p − q where it is above 0, shared again), and the guesses after it are dropped. The shares and
the draws are made up; the source checks on a small example that the rule gives exactly the large
model's shares."""

import random

from visuals import records, step

GUESSES = [("␣the", 0.90, 0.95), ("␣basil", 0.80, 0.85), ("␣with", 0.60, 0.30), ("␣a", 0.50, 0.10), ("␣sheet", 0.40, 0.30)]
DRAWS = [None, None, 0.3, 0.7]  # the random numbers of the guesses where p < q, made up


def kept():
    for i, (token, q, p) in enumerate(GUESSES):
        if p >= q:
            continue
        if DRAWS[i] < p / q:
            continue
        return i
    return len(GUESSES)


FIRST_OUT = kept()
assert FIRST_OUT == 3  # ␣the and ␣basil (p ≥ q), ␣with (0.3 < 0.30 / 0.60 = 0.5); ␣a: 0.7 > 0.10 / 0.50 = 0.2
assert round(GUESSES[2][2] / GUESSES[2][1], 2) == 0.5 and round(GUESSES[3][2] / GUESSES[3][1], 2) == 0.2

# The rule keeps the large model's shares: one guess from q, checked against p, 200,000 times.
Q = {"fleece": 0.5, "cloth": 0.3, "straw": 0.2}
P = {"fleece": 0.3, "cloth": 0.5, "straw": 0.2}
LEFT = {t: max(0.0, P[t] - Q[t]) for t in P}
rng = random.Random(5)
counts = dict.fromkeys(P, 0)
for _ in range(200_000):
    guess = rng.choices(list(Q), weights=list(Q.values()))[0]
    if rng.random() < min(1, P[guess] / Q[guess]):
        counts[guess] += 1
    else:
        counts[rng.choices(list(LEFT), weights=list(LEFT.values()))[0]] += 1
assert all(abs(counts[t] / 200_000 - P[t]) < 0.005 for t in P)


def speed_up(accepted, guesses, cost):
    """The paper's expected gain: tokens per large pass, over the time of a pass and the guesses,
    with `accepted` the chance a guess is kept and `cost` a small step's time over a large one's."""
    tokens = (1 - accepted ** (guesses + 1)) / (1 - accepted)
    return tokens, tokens / (1 + guesses * cost)


assert [round(v, 2) for v in speed_up(0.8, 5, 0.1)] == [3.69, 2.46]
assert [round(v, 2) for v in speed_up(0.4, 5, 0.1)] == [1.66, 1.11]
assert round(speed_up(0.3, 5, 0.1)[1], 2) == 0.95  # slower than the large model alone


def picture(scored, decided, new=None, now=None):
    rows = []
    for i, (token, q, p) in enumerate(GUESSES):
        verdict = ""
        if i < decided:
            verdict = "kept" if i < FIRST_OUT else ("no" if i == FIRST_OUT else "dropped")
        rows.append([token, f"{q:.2f}", f"{p:.2f}" if scored else "?", verdict or "…"])
    if new:
        rows[FIRST_OUT][3] = f"no: {new}"
    done = [i for i in range(min(decided, FIRST_OUT))]
    bad = [i for i in range(FIRST_OUT, min(decided, len(GUESSES)))]
    return records(["guess", "q", "p", "kept"], rows, focus="kept", done=done or None, bad=bad or None, now=now)


step("The answer so far: “Cover”. A small model guesses 5 more tokens, each with its share q.", picture(False, 0))
step("The large model scores all 5 guesses in **one pass**, as it reads many tokens at once: its shares p.", picture(True, 0))
step("␣the and ␣basil: p is at least q, so both are kept.", picture(True, 2))
step("␣with: p ÷ q = 0.5, and a random number from 0 to 1, 0.3, is below it: kept. ␣a: p ÷ q = 0.2, its number 0.7: not kept, so ␣sheet is dropped.", picture(True, 5))
step("The large model draws a token from what is left, ␣fleece: 4 tokens from one large pass instead of 1.", picture(True, 5, new="fleece", now=FIRST_OUT))
