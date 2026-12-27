"""Constrained decoding: when the app needs {"plant": …, "frost": true or false}, the tokens that
would break that form get no share, and the rest share 100% again. The shares are made up."""

from visuals import records, step

STEPS = [  # the text so far, then each candidate token, its share, and whether the form allows it
    ("", [("Sure", 45, False), ("{", 30, True), ("Here", 15, False), ("```", 10, False)]),
    ('{"plant": "basil", "frost": ', [("true", 40, True), ("yes", 35, False), ('"yes"', 15, False), ("false", 10, True)]),
    ('{"plant": "basil", "frost": true', [("}", 50, True), (",", 30, False), ("␣and", 15, False), (".", 5, False)]),
]


def after(candidates):
    allowed = sum(share for _, share, ok in candidates if ok)
    return [round(100 * share / allowed) if ok else 0 for _, share, ok in candidates]


def picture(candidates, now=None):
    shares = after(candidates)
    assert sum(shares) == 100
    rows = [[token, f"{share}%", f"{new}%"] for (token, share, _), new in zip(candidates, shares)]
    bad = [i for i, (_, _, ok) in enumerate(candidates) if not ok]
    return records(["next", "share", "allowed"], rows, focus="allowed", bad=bad, now=now)


assert after(STEPS[1][1]) == [80, 0, 0, 20] and after(STEPS[0][1])[1] == 100

step("The answer must be JSON. Unconstrained, “Sure” has 45%, and would break it. Only { can start the object.", picture(STEPS[0][1]))
step("“{” gets 100%. Later, the value of frost must be true or false: they share 100% again, 80% and 20%.", picture(STEPS[1][1], now=0))
step("After true the form has no key left, so only } is allowed. The output parses, whatever was likeliest.", picture(STEPS[2][1], now=0))
step("Sure of the form, not of the content: true may be wrong. Cut short, the answer never gets its }.", picture(STEPS[2][1], now=0))
