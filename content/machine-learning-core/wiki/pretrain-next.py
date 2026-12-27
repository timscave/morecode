"""The text is its own label: each token is the answer to the question 'what comes next?' asked at the
token before it. The shares are made up, to work the loss and the perplexity out by hand: a real
model gives a share to each of the 32,000 tokens, and the loss reads only the one of the token that
really came next."""

import math

from visuals import records, step

TOKENS = ["Cover", "␣the", "␣basil", "␣with", "␣fleece", "␣now", "."]
SHARES = [0.30, 0.10, 0.50, 0.25, 0.40, 0.70]  # made up: the share given to the token that came next
VOCABULARY = 32_000
assert len(TOKENS) == 7 and len(SHARES) == len(TOKENS) - 1

# Each printed loss is -ln(share) to 2 digits; the mean and the perplexity follow from the printed ones.
LOSSES = [round(-math.log(p), 2) for p in SHARES]
assert LOSSES == [1.20, 2.30, 0.69, 1.39, 0.92, 0.36]
TOTAL = round(sum(LOSSES), 2)
MEAN = round(TOTAL / len(LOSSES), 2)
assert (TOTAL, MEAN) == (6.86, 1.14)
exact = sum(-math.log(p) for p in SHARES) / len(SHARES)
assert round(exact, 2) == MEAN  # the printed losses do not drift from the exact ones
PERPLEXITY = round(math.exp(MEAN), 1)
assert PERPLEXITY == round(math.exp(exact), 1) == 3.1

# A model that knew nothing gives each of the 32,000 tokens the same share.
NOTHING = 1 / VOCABULARY
assert round(-math.log(NOTHING), 2) == 10.37 and round(math.exp(-math.log(NOTHING))) == VOCABULARY
# One that is always sure and right: loss 0 and perplexity 1.
assert math.exp(-math.log(1.0)) == 1


def table(upto, now=None, nothing=False):
    rows = []
    for i in range(len(SHARES)):
        if nothing:
            rows.append([TOKENS[i], TOKENS[i + 1], "1/32,000", "10.37"])
        elif i < upto:
            rows.append([TOKENS[i], TOKENS[i + 1], f"{SHARES[i]:.2f}", f"{LOSSES[i]:.2f}"])
        else:
            rows.append([TOKENS[i], TOKENS[i + 1], "?", "?"])
    return records(["after", "next", "share", "loss"], rows, focus="loss", now=now)


step(
    "The text is its own label. 7 tokens give 6 questions with their answers: after Cover comes ␣the, after ␣the comes ␣basil, and so on.",
    table(0),
)
for i in range(len(SHARES)):
    after = TOKENS[i]
    step(
        f"After the text up to {after} the model gave {TOKENS[i + 1]} a share of {SHARES[i]:.2f}. The loss is −ln {SHARES[i]:.2f} = {LOSSES[i]:.2f}.",
        table(i + 1, now=i),
    )
step(
    f"The mean of the 6 losses is {TOTAL} ÷ 6 = {MEAN}. The perplexity is e^{MEAN} = {PERPLEXITY}: as unsure as a pick among 3 equally likely tokens.",
    table(len(SHARES)),
)
step(
    "A model that knew nothing would give each of the 32,000 tokens a share of 1 ÷ 32,000: loss ln 32,000 = 10.37 at every place, perplexity 32,000.",
    table(len(SHARES), nothing=True),
)
