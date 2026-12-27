"""A reader opens a recipe at 12:30, and the page asks Bidnook for its top ad. Targeting leaves 25 ads, the model gives
each a chance of a click, and the auction ranks them by what a thousand views are worth."""

from visuals import at, go, scene, step

LIVE, LEFT = 50_000, 25
BIDS = {"spice box": (0.50, 0.022), "cookware": (0.80, 0.0125), "knife set": (2.00, 0.0045)}  # € a click, real chance
WORTH = {ad: round(bid * p * 1000, 2) for ad, (bid, p) in BIDS.items()}  # € for 1,000 views
assert WORTH == {"spice box": 11.0, "cookware": 10.0, "knife set": 9.0}
PAID = round(WORTH["cookware"] / (BIDS["spice box"][1] * 1000), 2)  # second price: the least that still wins
assert PAID == 0.45

s = scene(wide=(690, 290), narrow=(340, 470))
s.part("reader", "phone", at(60, 150, badge=(0, -52)), at(70, 70, badge=(0, -48)), name="Reader")
s.part("site", "browser", at(210, 150, badge=(0, -52)), at(250, 70, badge=(0, -48)), name="Recipe site")
s.part("bid", "server", at(370, 150, badge=(0, -52)), at(160, 220, badge=(110, 0)), name="Bidnook")
s.part("ads", "database", at(540, 70, value=(0, -52)), at(70, 380, value=(0, 72)), name="Live ads")
s.part("model", "server", at(540, 230, badge=(100, 0)), at(250, 380, badge=(0, 72)), name="Click model")
s.wire("open", "reader", "site")
s.wire("ask", "site", "bid")
s.wire("find", "bid", "ads", shift=(-12, 0), narrow={"shift": (-14, 0)})
s.wire("score", "bid", "model", shift=(12, 0), narrow={"shift": (14, 0)})

step(
    "12:30: a reader opens a lentil soup recipe. The site asks Bidnook for its top ad; 100 ms.",
    s.draw(now=["ask", "bid"], badges={"bid": "100 ms"}, values={"ads": "50,000 live"}, moves=[go("open", "ask", tag="ad?")]),
)
step(
    "Targeting and the advertisers' budgets leave **25** of the 50,000 live ads for this page.",
    s.draw(now=["find", "ads"], badges={"bid": "100 ms"}, values={"ads": "25 left"}, moves=[go("find", tag="recipe, phone")]),
)
step(
    "The model gives each of the 25 a chance of a click: spice box **2.2 in 100**, cookware 1.25.",
    s.draw(now=["score", "model"], values={"ads": "25 left"}, badges={"model": "25 chances"}, moves=[go("score", tag="25 ads")]),
)
step(
    "Bid × chance × 1,000: spice box €11, cookware €10. The spice box wins, at €0.45 a click.",
    s.draw(now=["bid"], values={"ads": "25 left"}, badges={"bid": ("spice box", "done"), "model": "25 chances"}),
)
step(
    "The ad is shown and the view logged. A click within 10 minutes makes its label 1.",
    s.draw(now=["ask", "open", "reader"], back=["ask", "open"], values={"ads": "25 left"}, badges={"bid": ("spice box", "done"), "reader": "view logged"}, moves=[go("-ask", "-open", tag="ad")]),
)
