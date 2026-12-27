"""Payment P-58213 at Paywren: features read, a chance from the model, and the answer of the three that costs least."""

from visuals import at, go, scene, step

# The chance comes from fraud-sample.py's model; here only the result, which that source asserts.
Q, P = 0.724, 0.026  # what the model trained on its sample says, and the chance once corrected back
assert round(Q / (Q + 100 * (1 - Q)), 3) == P
ASK_FROM, REFUSE_FROM = 2 / 92, 18 / 28
assert ASK_FROM < P < REFUSE_FROM  # so: question

s = scene(wide=(690, 300), narrow=(340, 430))
s.part("shop", "browser", at(60, 70), at(60, 60), name="Shoe shop")
s.part("pay", "shield", at(250, 70, badge=(0, -46)), at(250, 60, badge=(0, -46)), name="Paywren")
s.part("store", "database", at(150, 200, value=(0, 66)), at(80, 200, value=(0, 72)), name="Features")
s.part("model", "server", at(350, 200, badge=(64, -20)), at(250, 200, badge=(-70, -10)), name="Model")
s.part("bank", "key", at(460, 70), at(60, 350), name="Card's bank")
s.part("payer", "phone", at(630, 70, badge=(0, -46)), at(250, 350, badge=(0, -46)), name="Payer")
s.wire("send", "shop", "pay")
s.wire("read", "pay", "store", leave="bottom", enter="top", shift=(-14, 0), narrow={"points": [(236, 118), (236, 140), (80, 140), (80, 161)]})
s.wire("score", "pay", "model", leave="bottom", enter="top", shift=(14, 0), narrow={"points": [(264, 118), (264, 140), (250, 140), (250, 160)]})
s.wire("ask", "pay", "bank", narrow={"points": [(282, 60), (322, 60), (322, 292), (60, 292), (60, 329)]})
s.wire("check", "bank", "payer")

FEATURES = "1, 1, new, same"
step(
    "A shoe shop sends Paywren **P-58213**: €84, on a card whose usual is €42. Paywren has 100 ms.",
    s.draw(now=["send", "pay"], badges={"pay": "100 ms"}, values={"store": "every card"}, moves=[go("send", tag="€84")]),
)
step(
    "Features: 1 doubling, **1 payment** in the ten minutes before, a new device, the same country.",
    s.draw(now=["read", "store"], badges={"pay": "100 ms"}, values={"store": FEATURES}, moves=[go("read", tag="P-58213")]),
)
step(
    "The model says **2.6 in 100**: above 2.2, below 64. Of the three answers, question costs least.",
    s.draw(now=["score", "model"], badges={"pay": "question", "model": "2.6 in 100"}, values={"store": FEATURES}, moves=[go("score", tag="4 numbers")]),
)
step(
    "The bank asks the payer to confirm in its app. A fraud dispute then usually moves to the bank.",
    s.draw(now=["ask", "check", "payer"], badges={"pay": "question", "payer": "confirm €84?"}, values={"store": FEATURES}, moves=[go("ask", "check", tag="?")]),
)
step(
    "The payer confirms, and it goes through. A good payer gives up here with a chance of 0.1.",
    s.draw(now=["send", "pay"], back=["send"], badges={"pay": ("accepted", "done"), "payer": ("confirmed", "done")}, values={"store": FEATURES}, moves=[go("-send", tag="yes")]),
)
