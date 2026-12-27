"""A CASE, one product at a time: which branch catches it."""

from visuals import records, step

BRANCHES = [
    ("price IS NULL", "ask us", lambda price: price is None),
    ("price < 3", "small treat", lambda price: price is not None and price < 3),
    ("price < 10", "regular", lambda price: price is not None and price < 10),
    ("ELSE", "splurge", lambda price: True),
]
COLS = ["branch", "gives"]
WHY = {
    2.2: "**2.20** is not NULL, so it goes on. It is below 3: `small treat`, and the rest is not looked at.",
    3.8: "**3.80** is not below 3. It is below 10: `regular`. That branch need not say \"from 3\".",
    21: "**21.00** passes all the tests without a true one. `ELSE` takes what is left: `splurge`.",
    None: "**NULL** is caught at the top. Without that branch it would fall down to `ELSE`.",
}
for price, say in WHY.items():
    stop = next(n for n, (_, _, test) in enumerate(BRANCHES) if test(price))
    assert BRANCHES[stop][1] in {2.2: "small treat", 3.8: "regular", 21: "splurge", None: "ask us"}[price]
    step(
        say,
        records(COLS, [row[:2] for row in BRANCHES], done=stop, open=range(stop), notes={n: "not true" for n in range(stop)}),
    )
