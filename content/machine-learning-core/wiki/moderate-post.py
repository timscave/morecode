"""Post 7746 at Pebblepost: no list or rule matches, the scam model says 0.62, so it waits for a person, by expected
harm, and a reviewer removes it."""

from visuals import at, go, scene, step

CHANCE, LOOK, ALONE = 0.62, 0.1, 0.95  # scam: a person looks from 0.1 (moderate-threshold.py), the model alone from 0.95
assert LOOK <= CHANCE < ALONE
VIEWS, MISS = 2_000, 10  # views to come if left up, and a missed scam's cost in reviews, as in moderate-queue.py
HARM = round(VIEWS * CHANCE * MISS)
assert HARM == 12_400

s = scene(wide=(690, 300), narrow=(340, 460))
s.part("author", "phone", at(60, 70, badge=(0, -48)), at(70, 60, badge=(0, -44)), name="Author")
s.part("app", "server", at(250, 70, badge=(0, -48)), at(250, 60, badge=(0, -44)), name="Pebblepost")
s.part("lists", "shield", at(150, 220, badge=(-80, 0)), at(70, 210, badge=(0, 66)), name="Lists, rules")
s.part("model", "server", at(350, 220, badge=(90, 0)), at(250, 210, badge=(0, 66)), name="Model")
s.part("queue", "queue", at(470, 70, badge=(0, -48)), at(250, 370, badge=(0, -48)), name="Queue")
s.part("person", "person", at(630, 70, badge=(0, -48)), at(70, 370, badge=(0, -48)), name="Reviewer")
s.wire("post", "author", "app")
s.wire("check", "app", "lists", leave="bottom", enter="top", shift=(-14, 0), narrow={"points": [(236, 118), (236, 140), (70, 140), (70, 172)]})
s.wire("score", "app", "model", leave="bottom", enter="top", shift=(14, 0), narrow={"points": [(264, 118), (264, 172)]})
s.wire("wait", "app", "queue", narrow={"points": [(292, 60), (322, 60), (322, 370), (300, 370)]})
s.wire("review", "queue", "person")

step(
    "14:02: an account 3 days old posts concert tickets at half price, to be paid outside the app.",
    s.draw(now=["post", "app"], badges={"app": "post 7746"}, moves=[go("post", tag="post")]),
)
step(
    "No list or rule matches: no copy of a known scam photo, no blocked link.",
    s.draw(now=["check", "lists"], badges={"lists": "no match"}, moves=[go("check", tag="7746")]),
)
step(
    f"The scam head says {CHANCE}: from {LOOK} a person looks, from {ALONE} the model removes alone.",
    s.draw(now=["score", "model"], badges={"lists": "no match", "model": f"scam {CHANCE}"}, moves=[go("score", tag="7746")]),
)
step(
    f"Kept out of feeds, it waits: {VIEWS:,} views to come if left up × {CHANCE} × {MISS} = {HARM:,}.",
    s.draw(now=["wait", "queue"], badges={"model": f"scam {CHANCE}", "queue": f"2nd, {HARM:,}"}, moves=[go("wait", tag="7746")]),
)
step(
    "14:20: a reviewer says scam. Removed after 140 views; the author is told the rule and may appeal.",
    s.draw(now=["review", "person"], badges={"queue": f"2nd, {HARM:,}", "person": ("scam", "done"), "app": ("removed", "done")}, moves=[go("review", tag="7746")]),
)
