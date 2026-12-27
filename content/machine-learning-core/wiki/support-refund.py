"""A refund at Kettlebay: the model only asks; the shop's program checks the rules in code, pays once with a key even
when the request is sent twice, and sends a larger refund to a person for a yes."""

from visuals import at, go, scene, step

ONE_CAP, MONTH_CAP, DAYS = 50, 100, 30  # euros a refund, euros a customer and month, days after delivery
ORDER, PRICE, AGE, THIS_MONTH = "K-40917", 39, 3, 0  # Hana's kettle: €39, delivered 3 days ago, nothing refunded this month
assert PRICE <= ONE_CAP and THIS_MONTH + PRICE <= MONTH_CAP and AGE <= DAYS
PANS = 80  # a set of pans, over the cap of one refund
assert PANS > ONE_CAP

s = scene(wide=(690, 280), narrow=(340, 440))
s.part("bot", "server", at(70, 80, badge=(0, -46)), at(70, 60, badge=(0, -46)), name="Model")
s.part("rules", "shield", at(270, 80, badge=(0, -46)), at(250, 60, badge=(0, -46)), name="Refund program")
s.part("pay", "table", at(470, 80, badge=(0, -46), value=(100, 0)), at(250, 200, badge=(-80, -20), value=(0, 66)), name="Payments")
s.part("orders", "database", at(270, 220, value=(110, 0)), at(70, 200, value=(0, 66)), name="Orders")
s.part("lead", "person", at(470, 220, badge=(64, 0)), at(160, 360, badge=(0, -46)), name="Team lead")
s.wire("request", "bot", "rules")
s.wire("check", "rules", "orders", narrow={"points": [(236, 118), (236, 140), (70, 140), (70, 161)]})
s.wire("refund", "rules", "pay", narrow={"points": [(264, 118), (264, 140), (250, 140), (250, 168)]})
s.wire("yes", "rules", "lead", points=[(286, 138), (286, 160), (470, 160), (470, 182)], narrow={"points": [(284, 60), (322, 60), (322, 360), (185, 360)]})

KEY = f"{ORDER}-1"
step(
    f"The model writes `ask_refund({ORDER}, dented)`. Hana's id is from the session, not the model.",
    s.draw(now=["request", "rules"], badges={"rules": "asked"}, moves=[go("request", tag=ORDER)]),
)
step(
    f"Checked in code: Hana's, delivered {AGE} days ago, not refunded, €{PRICE} ≤ €{ONE_CAP}, €0 of €{MONTH_CAP} this month.",
    s.draw(now=["check", "orders"], badges={"rules": "checking"}, values={"orders": "delivered"}, moves=[go("check", "-check", tag="5 rules")]),
)
step(
    f"All pass. It refunds with the key **{KEY}**, made before the first try.",
    s.draw(now=["refund", "pay"], done=["rules"], badges={"rules": ("yes", "done"), "pay": f"−€{PRICE}"}, values={"pay": "1 refund", "orders": "delivered"}, moves=[go("refund", tag=KEY)]),
)
step(
    "The reply times out; sent again with the same key, it gets the first answer, no second refund.",
    s.draw(now=["refund", "pay"], done=["rules"], badges={"pay": "seen key"}, values={"pay": "1 refund", "orders": "delivered"}, moves=[go("refund", "-refund", tag=KEY)]),
)
step(
    f"Another chat asks €{PANS} for a set of pans, over €{ONE_CAP}: it waits for a team lead's yes.",
    s.draw(now=["yes", "lead"], open=["rules"], badges={"rules": "waits", "lead": f"€{PANS}?"}, values={"pay": "1 refund", "orders": "delivered"}, moves=[go("yes", tag=f"€{PANS}")]),
)
