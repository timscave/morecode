"""Dalia opens Clipmere at 20:14: four sources find 800 of its 20 million videos, a ranking model scores those 800 and
keeps 100, and a last step for variety and rules leaves the 20 her home page shows."""

from visuals import at, go, scene, step

CATALOG = 20_000_000
SOURCES = {"two-tower": 400, "followed": 200, "trending": 100, "new": 100}  # assumed, none found twice
CANDIDATES, RANKED, SHOWN = sum(SOURCES.values()), 100, 20
assert CANDIDATES == 800 and CATALOG // CANDIDATES == 25_000

s = scene(wide=(690, 280), narrow=(340, 470))
s.part("dalia", "phone", at(50, 150, badge=(0, -52)), at(70, 70, badge=(0, -48)), name="Dalia")
s.part("app", "server", at(190, 150, badge=(0, -52)), at(250, 70, badge=(0, -50)), name="Clipmere")
s.part("sources", "database", at(330, 150, value=(0, -52)), at(250, 220, value=(0, 72)), name="4 sources")
s.part("rank", "server", at(470, 150, badge=(0, -52)), at(70, 220, badge=(0, -50)), name="Ranking")
s.part("last", "shield", at(610, 150, badge=(0, -52)), at(70, 380, badge=(110, 0)), name="Last step")
s.wire("open", "dalia", "app")
s.wire("find", "app", "sources")
s.wire("score", "sources", "rank")
s.wire("keep", "rank", "last")
s.wire("page", "last", "app", points=[(610, 208), (610, 250), (190, 250), (190, 208)], narrow={"points": [(70, 438), (70, 455), (328, 455), (328, 70), (283, 70)]})

step(
    "20:14: Dalia opens Clipmere. **20 million** videos, 200 ms, and 20 places on her home page.",
    s.draw(now=["open", "app"], badges={"app": "200 ms"}, values={"sources": "20M videos"}, moves=[go("open", tag="home")]),
)
step(
    "Four sources find **800**: 400 by her vector, 200 from channels she follows, 100 trending, 100 new.",
    s.draw(now=["find", "sources"], badges={"app": "200 ms"}, values={"sources": "800 found"}, moves=[go("find", tag="Dalia")]),
)
step(
    "The ranking model scores each of the 800 for a click, the minutes and regret, and keeps **100**.",
    s.draw(now=["score", "rank"], values={"sources": "800 found"}, badges={"rank": "100 kept"}, moves=[go("score", tag="800")]),
)
step(
    "The last step: at most 2 from a channel, nothing she watched this month. **20** are left.",
    s.draw(now=["keep", "last"], values={"sources": "800 found"}, badges={"rank": "100 kept", "last": "20 left"}, moves=[go("keep", tag="100")]),
)
step(
    "Her home page shows the 20. She taps the 3rd, and the log keeps what was shown and where.",
    s.draw(now=["page", "open", "dalia"], back=["open"], values={"sources": "800 found"}, badges={"last": "20 left", "dalia": ("taps 3rd", "done")}, moves=[go("page", "-open", tag="20")]),
)
