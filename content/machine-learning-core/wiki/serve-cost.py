"""When the model is late for 100 requests a day, what should the check answer? Approve all, decline all,
or a simple rule, with the costs assumed: a bad rental costs €150, or €650 for the kind of request the
check declines; a declined rental loses its €3 fee."""

from visuals import records, step

LATE, DECLINED_KIND = 100, 4  # 100 late requests a day, 4 of them of the kind the check declines (about 1 in 26)
ORDINARY = LATE - DECLINED_KIND
RISK, RISK_KIND = 1 / 1_000, 10 / 1_000  # bad rentals if approved
CLAIM, CLAIM_KIND, FEE = 150, 650, 3  # euros

approve_claims = ORDINARY * RISK * CLAIM + DECLINED_KIND * RISK_KIND * CLAIM_KIND
rule_claims = ORDINARY * RISK * CLAIM  # the rule declines new renters asking over €400: the 4
decline_fees = ORDINARY * FEE  # the 4 would be declined anyway
assert round(approve_claims, 2) == 40.40 and round(rule_claims, 2) == 14.40 and decline_fees == 288


def money(x):
    return f"€{x:.2f}" if x != int(x) else f"€{int(x)}"


ROWS = [
    ("approve", approve_claims, 0),
    ("decline", 0, decline_fees),
    ("the rule", rule_claims, 0),
]


def table(claims=False, fees=False, totals=False, now=None, done=None):
    rows = [
        [
            name,
            money(c) if claims else "",
            money(f) if fees else "",
            money(c + f) if totals else "",
        ]
        for name, c, f in ROWS
    ]
    return records(["if late", "claims", "fees", "a day"], rows, focus=None, now=now, done=done)


assert min(ROWS, key=lambda r: r[1] + r[2])[0] == "the rule"
step("100 late requests a day: 96 ordinary and 4 of the kind the check declines. Three answers to try.", table())
step("Approve all: 96 × 1 in 1,000 × €150 + 4 × 10 in 1,000 × €650 = **€40.40**. The rule declines the 4: **€14.40**.", table(claims=True, now=[0, 2]))
step("Decline all loses the €3 fee on the 96 ordinary requests: **€288**. The rule loses none.", table(claims=True, fees=True, now=1))
step("A day's total: the rule is the lowest of these three, at €14.40.", table(claims=True, fees=True, totals=True, done=2))
