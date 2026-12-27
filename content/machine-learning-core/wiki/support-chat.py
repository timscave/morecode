"""Hana's conversation with Kettlebay's assistant: the orders read from the session, the help page found, a refund
the model asks for and the shop's program decides, and an answer with its source. The words are made up."""

from visuals import at, go, scene, step

ORDER, PRICE, DAYS = "K-40917", 39, 3  # a kettle, delivered 3 days ago
ONE_CAP, DAYS_CAP = 50, 30  # the program's rules: a refund at most €50, within 30 days of delivery
assert PRICE <= ONE_CAP and DAYS <= DAYS_CAP

s = scene(wide=(690, 300), narrow=(340, 450))
s.part("hana", "phone", at(60, 70, badge=(0, -46)), at(60, 60, badge=(0, -46)), name="Hana")
s.part("bot", "server", at(250, 70, badge=(0, -46)), at(250, 60, badge=(0, -46)), name="Assistant")
s.part("help", "file", at(150, 210, value=(0, 66)), at(80, 200, value=(0, 66)), name="Help pages")
s.part("orders", "database", at(350, 210, value=(0, 66)), at(250, 200, value=(0, 66)), name="Orders")
s.part("rules", "shield", at(460, 70, badge=(0, -46)), at(80, 360, badge=(0, -46)), name="Refund rules")
s.part("pay", "table", at(630, 70, badge=(0, -46)), at(250, 360, badge=(0, -46)), name="Payments")
s.wire("ask", "hana", "bot")
s.wire("search", "bot", "help", leave="bottom", enter="top", shift=(-14, 0), narrow={"points": [(236, 118), (236, 140), (80, 140), (80, 164)]})
s.wire("read", "bot", "orders", leave="bottom", enter="top", shift=(14, 0), narrow={"points": [(264, 118), (264, 140), (250, 140), (250, 161)]})
s.wire("request", "bot", "rules", narrow={"points": [(284, 60), (322, 60), (322, 292), (20, 292), (20, 360), (48, 360)]})
s.wire("refund", "rules", "pay", narrow={})

FOUND = {"help": "Returns §2", "orders": f"{ORDER}, €{PRICE}"}
step(
    "Hana, signed in, writes: my kettle came dented, can I have my money back?",
    s.draw(now=["ask", "bot"], badges={"bot": "signed in: Hana"}, moves=[go("ask", tag="dented")]),
)
step(
    "The program reads **Hana's** orders, from the session; the search finds the help page on damage.",
    s.draw(now=["search", "read", "help", "orders"], values=FOUND, moves=[go("search", tag="damage?"), go("read", tag="Hana")]),
)
step(
    f"The model asks for a refund of {ORDER}. It writes a request; it pays nothing itself.",
    s.draw(now=["request", "rules"], values=FOUND, badges={"rules": "asked: €39"}, moves=[go("request", tag=ORDER)]),
)
step(
    f"The program checks: Hana's, delivered {DAYS} days ago, not refunded, €{PRICE} under €{ONE_CAP}. It refunds once.",
    s.draw(now=["refund", "pay"], done=["rules"], values=FOUND, badges={"rules": ("yes", "done"), "pay": f"−€{PRICE}"}, moves=[go("refund", tag="key")]),
)
step(
    "The answer says what was done and where the rule is written: Returns §2.",
    s.draw(now=["ask", "hana"], back=["ask"], values=FOUND, badges={"hana": ("€39 back", "done"), "pay": ("refunded", "done")}, moves=[go("-ask", tag="§2")]),
)
