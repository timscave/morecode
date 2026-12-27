"""When the model is late for 104 requests a day, what should the check answer? Approve all, decline all,
or a simple rule, with the costs assumed: a bad rental costs €150, or €650 for the kind of request the
check declines; every declined request loses its €3 fee. Late requests are assumed to be like all."""

from visuals import records, step

LATE, DECLINED_KIND = 104, 4  # 1 in 100 of the 10,400 requests a day, 4 of them of the kind the check declines (1 in 26)
assert LATE == 10_400 // 100 and DECLINED_KIND == LATE // 26
ORDINARY = LATE - DECLINED_KIND
RISK, RISK_KIND = 1 / 1_000, 10 / 1_000  # bad rentals if approved
CLAIM, CLAIM_KIND, FEE = 150, 650, 3  # euros

approve_claims = ORDINARY * RISK * CLAIM + DECLINED_KIND * RISK_KIND * CLAIM_KIND
decline_fees = LATE * FEE  # every request declined loses the fee, the 4 of the kind too
rule_claims = ORDINARY * RISK * CLAIM  # the rule declines new renters asking over €400: the 4
rule_fees = DECLINED_KIND * FEE
assert round(approve_claims, 2) == 41 and round(rule_claims, 2) == 15
assert decline_fees == 312 and rule_fees == 12 and round(rule_claims + rule_fees, 2) == 27


def money(x):
    return f"€{x:.2f}" if x != int(x) else f"€{int(x)}"


ROWS = [
    ("approve", approve_claims, 0),
    ("decline", 0, decline_fees),
    ("the rule", rule_claims, rule_fees),
]
assert min(ROWS, key=lambda r: r[1] + r[2])[0] == "the rule"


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


step("104 late requests a day: 100 ordinary and 4 of the kind the check declines. Three answers to try.", table())
step("Approve all: 100 × 1 in 1,000 × €150 + 4 × 10 in 1,000 × €650 = **€41** in claims. The rule declines the 4: **€15**.", table(claims=True, now=[0, 2]))
step("A declined request loses its €3 fee. Decline all: 104 × €3 = **€312**. The rule: 4 × €3 = **€12**.", table(claims=True, fees=True, now=[1, 2]))
step("A day's total: the rule is the lowest of these three, at €27.", table(claims=True, fees=True, totals=True, done=2))
