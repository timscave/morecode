"""A rule written by hand flags the scams it was written for. A model fitted to checked listings learns the new kind."""

import math

from visuals import records, step

# Listings a person checked: price as a % of the usual price for such a bike, days since the seller joined,
# and whether it was a scam (1) or not (0). A real listing has much more.
MONDAY = [(25, 1, 1), (35, 3, 1), (20, 2, 1), (30, 4, 1), (95, 300, 0), (80, 60, 0), (105, 700, 0), (70, 120, 0)]
MONTH = [(65, 1, 1), (60, 2, 1), (70, 1, 1), (62, 2, 1), (60, 500, 0), (85, 250, 0), (95, 2, 0), (75, 800, 0)]
# Listings that came later, none of them among the rows above. The fourth scam is a hacked account, years old.
NEW = [(30, 5, 1), (63, 1, 1), (68, 2, 1), (64, 1, 1), (66, 900, 1), (90, 400, 0), (55, 600, 0), (100, 3, 0)]
CHECKED = MONDAY + MONTH
assert not set(NEW) & set(CHECKED)


def rule(price, days):
    """Written by hand on Monday: flag a price under 40% of the usual."""
    return price < 40


# The model: logistic regression on the two numbers, each scaled by the checked listings' mean and spread,
# fitted by gradient descent on the log loss (the same loop as the lesson on gradient descent).
means = [sum(row[i] for row in CHECKED) / len(CHECKED) for i in (0, 1)]
spreads = [math.sqrt(sum((row[i] - means[i]) ** 2 for row in CHECKED) / len(CHECKED)) for i in (0, 1)]


def scaled(price, days):
    return [(value - means[i]) / spreads[i] for i, value in enumerate((price, days))]


def chance(weights, bias, price, days):
    z = bias + sum(w * x for w, x in zip(weights, scaled(price, days)))
    return 1 / (1 + math.exp(-z))


weights, bias, ETA = [0.0, 0.0], 0.0, 0.5
for _ in range(3000):
    gradient, gradient_bias = [0.0, 0.0], 0.0
    for price, days, scam in CHECKED:
        miss = chance(weights, bias, price, days) - scam
        gradient = [g + miss * x / len(CHECKED) for g, x in zip(gradient, scaled(price, days))]
        gradient_bias += miss / len(CHECKED)
    weights = [w - ETA * g for w, g in zip(weights, gradient)]
    bias -= ETA * gradient_bias
# A cheaper price and a newer seller both raise the chance of a scam.
assert weights[0] < 0 and weights[1] < 0


def model(price, days):
    return chance(weights, bias, price, days) > 0.5


def row(listing, rule_on=True, model_on=False):
    price, days, scam = listing
    flag = lambda says: "flag" if says else "pass"
    return [
        f"{price}%",
        str(days),
        "scam" if scam else "ok",
        flag(rule(price, days)) if rule_on else "—",
        flag(model(price, days)) if model_on else "—",
    ]


def picture(rows, model_on=False, now=()):
    return records(
        ["price %", "days", "truth", "rule", "model"],
        [row(listing, True, model_on) for listing in rows],
        focus="model" if model_on else "rule",
        now=list(now),
    )


def caught(rows, check):
    return sum(1 for price, days, scam in rows if scam and check(price, days)), sum(scam for _, _, scam in rows)


def false_alarms(rows, check):
    return sum(1 for price, days, scam in rows if not scam and check(price, days))


# Monday: the rule flags all 3 scams and no good listing.
assert caught(MONDAY, rule) == (4, 4) and false_alarms(MONDAY, rule) == 0
# A month later, scams ask 60 to 70% from sellers who joined a day or two ago: the rule flags none of 3.
assert all(60 <= price <= 70 and days <= 2 for price, days, scam in MONTH if scam)
assert caught(MONTH, rule) == (0, 4) and false_alarms(MONTH, rule) == 0
# The model, on the rows it was fitted to: every scam and no good listing, from Monday and the month.
assert caught(CHECKED, model) == (8, 8) and false_alarms(CHECKED, model) == 0
# On listings it has not seen: the rule flags 1 of 5 scams, the model 4 of 5, and neither flags a good listing.
assert caught(NEW, rule) == (1, 5) and caught(NEW, model) == (4, 5)
assert false_alarms(NEW, rule) == false_alarms(NEW, model) == 0
# The one it misses is the hacked account: it joined 900 days ago, and nothing checked looks like it.
assert [listing for listing in NEW if listing[2] and not model(listing[0], listing[1])] == [(66, 900, 1)]

step(
    "Price as a % of the usual, and days since the seller joined. The rule flags under 40%.",
    picture(MONDAY),
)
step(
    "A month later scams ask 60 to 70% from sellers who joined a day or two ago. The rule flags 0 of 4.",
    picture(MONTH, now=[0, 1, 2, 3]),
)
step(
    "A model fitted to the 16 checked listings learns that a low price and a new seller point to a scam.",
    picture(MONTH, model_on=True),
)
step(
    "On 8 new listings it flags 4 of 5 scams, the rule 1. A scam from a 900-day-old account slips by.",
    picture(NEW, model_on=True, now=[4]),
)
