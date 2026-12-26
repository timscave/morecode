"""The map of the section: a tool rented on Borrowbench meets two models, and its outcome, known
weeks later, becomes a label they learn from."""

from visuals import at, go, scene, step

s = scene(wide=(680, 270), narrow=(340, 430))
s.part("renter", "phone", at(60, 70), at(60, 60), name="Renter")
s.part("ranking", "server", at(330, 70, badge=(0, -46)), at(250, 60, badge=(0, -46)), name="Search ranking")
s.part("check", "shield", at(600, 70, badge=(0, -46)), at(250, 200, badge=(-100, -40)), name="Rental check")
s.part("owner", "person", at(60, 210), at(60, 350), name="Owner")
s.part("claims", "person", at(330, 210, badge=(0, -46)), at(250, 350, badge=(-90, -40)), name="Claims team")
s.part("data", "table", at(600, 210, badge=(-100, -30)), at(60, 200, badge=(0, -46)), name="Training data")
s.wire("search", "renter", "ranking")
s.wire("book", "ranking", "check")
s.wire("claim", "owner", "claims")
s.wire("label", "claims", "data", narrow={"points": [(250, 300), (250, 280), (150, 280), (150, 212), (104, 212)]})
s.wire("learn", "data", "check", narrow={"points": [(104, 190), (206, 190)]})

step(
    "A renter looks for a hedge trimmer. The **search ranking** puts the tools near them in order.",
    s.draw(now=["search", "ranking"], badges={"ranking": "12 tools"}, moves=[go("search", tag="hedge trimmer")]),
)
step(
    "They tap Book on the first one. The **rental check** has 50 ms to say yes or no: yes.",
    s.draw(now=["book", "check"], badges={"check": ("approved", "done")}, moves=[go("book", tag="Book")]),
)
step(
    "The trimmer comes back with a bent blade. Its owner claims, and the **claims team** upholds it.",
    s.draw(now=["claim", "claims"], badges={"claims": "upheld"}, moves=[go("claim", tag="claim")]),
)
step(
    "The upheld claim makes the rental a **bad** label. One with no claim in 28 days becomes a good one.",
    s.draw(now=["label", "data"], badges={"data": "+1 bad rental"}, moves=[go("label", tag="bad")]),
)
step(
    "The rental check is trained again on such labels, so it follows what renters do now.",
    s.draw(now=["learn", "check"], badges={"check": ("trained again", "done")}, moves=[go("learn")]),
)
