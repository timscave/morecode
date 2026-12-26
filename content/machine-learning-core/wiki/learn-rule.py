"""A rule written by hand flags the scams it was written for. A model that counts words learns the new kind."""

from visuals import records, step

# Listings that a person checked: what they say, and whether they were scams. The words are the ones that
# decide; a real listing has more.
MONDAY = [("wire transfer", True), ("city, pick up", False), ("wire transfer", True), ("kids bike", False), ("road bike", False), ("city bike", False)]
MONTH = [("wire transfer", True), ("gift card", True), ("city, 4 years", False), ("gift card only", True), ("pick up only", False), ("road, tyres", False)]
NEXT_DAY = [("gift card only", True), ("wire transfer", True), ("crypto only", True), ("city, pick up", False), ("kids bike", False), ("road bike", False)]


def rule(text):
    """Written by hand, on Monday: flag a listing that says `wire transfer`."""
    return "wire transfer" in text


def learn(examples):
    """A model that counts words: a word is a signal when it is in at least 2 scams and in no good listing."""
    in_scams, in_good = {}, {}
    for text, scam in examples:
        for word in set(text.replace(",", "").split()):
            counts = in_scams if scam else in_good
            counts[word] = counts.get(word, 0) + 1
    return {word for word, n in in_scams.items() if n >= 2 and word not in in_good}


def model(signals):
    return lambda text: any(word in signals for word in text.replace(",", "").split())


signals = learn(MONDAY + MONTH)
assert signals == {"wire", "transfer", "gift", "card"}
learned = model(signals)


def shown(rows, rule_on=True, model_on=False):
    flag = lambda says: "flag" if says else "pass"
    return [[text, "scam" if scam else "ok", flag(rule(text)) if rule_on else "—", flag(learned(text)) if model_on else "—"] for text, scam in rows]


def picture(rows, rule_on=True, model_on=False, now=()):
    return records(["listing", "truth", "rule", "model"], shown(rows, rule_on, model_on), focus="model" if model_on else "rule", now=list(now))


def caught(rows, check):
    return sum(1 for text, scam in rows if scam and check(text)), sum(1 for _, scam in rows if scam)


def false_alarms(rows, check):
    return sum(1 for text, scam in rows if not scam and check(text))


# Monday: the rule catches both scams and flags no good listing.
assert caught(MONDAY, rule) == (2, 2) and false_alarms(MONDAY, rule) == 0
# A month later, 1 of 3 scams is flagged.
assert caught(MONTH, rule) == (1, 3) and false_alarms(MONTH, rule) == 0
# The model, on rows it learned from: all 3, and no good listing.
assert caught(MONTH, learned) == (3, 3) and false_alarms(MONTH, learned) == 0
# Next day, rows it has not seen: the rule flags 1 of 3 scams, the model 2 of 3 (it has no word for `crypto`).
assert caught(NEXT_DAY, rule) == (1, 3) and caught(NEXT_DAY, learned) == (2, 3)
assert false_alarms(NEXT_DAY, rule) == false_alarms(NEXT_DAY, learned) == 0

step(
    "A rule written by hand: flag a listing that says `wire transfer`. On 6 listings a person checked, it flags both scams.",
    picture(MONDAY),
)
step(
    "A month later scammers write `gift card`. Of 3 scams, the rule flags 1. It must be rewritten each time.",
    picture(MONTH, now=[1, 3]),
)
step(
    "The checked listings are examples. A model that counts words learns `gift`, `card`, `wire` and `transfer`: 3 of 3 flagged.",
    picture(MONTH, model_on=True),
)
step(
    "On 6 listings it has never seen, it flags 2 of 3 scams, the rule 1. It knows nothing of `crypto` until people check some.",
    picture(NEXT_DAY, model_on=True, now=[2]),
)
