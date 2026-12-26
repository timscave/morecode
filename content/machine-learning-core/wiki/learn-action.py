"""A business question becomes a prediction, and the prediction becomes an action."""

from visuals import at, go, scene, step

LISTINGS, CHECKED = 20_000, 500  # a day; what people can check in a day (assumed)
assert LISTINGS - CHECKED == 19_500 and CHECKED / LISTINGS == 0.025

s = scene(wide=(680, 340), narrow=(340, 470))
s.part("new", "phone", at(80, 130), at(70, 60), name="Listings", note="20,000 a day")
s.part("check", "server", at(340, 130, badge=(0, -56)), at(70, 220, badge=(0, 84)), name="Scam check")
s.part("person", "person", at(600, 80, badge=(0, -54)), at(260, 150, badge=(0, -50)), name="A person", note="checks 500 a day")
s.part("live", "browser", at(600, 245, badge=(0, -50)), at(260, 320, badge=(0, -50)), name="Live site")
s.wire("score", "new", "check", narrow={"points": [(70, 135), (70, 180)]})
s.wire("hold", "check", "person", points=[(374, 122), (470, 122), (470, 80), (575, 80)], narrow={"points": [(104, 212), (170, 212), (170, 150), (235, 150)]})
s.wire("go", "check", "live", points=[(374, 138), (480, 138), (480, 245), (558, 245)], narrow={"points": [(104, 228), (180, 228), (180, 320), (218, 320)]})

step("The question: people can check 500 of 20,000 new listings a day. **Which 500?**", s.draw(now=["person", "new"]))
step(
    "The prediction: the scam check gives each listing a **score**, how likely it is a scam, from what the listing shows.",
    s.draw(now=["score", "check"], badges={"check": "a score"}, moves=[go("score", tag="listing")]),
)
step(
    "The action: the 500 with the highest scores **wait for a person**.",
    s.draw(now=["hold", "person"], badges={"person": "500 wait"}, moves=[go("hold", tag="500")]),
)
step(
    "The other 19,500 go live. A score nobody acts on would change nothing.",
    s.draw(now=["go", "live"], badges={"live": "19,500 live"}, moves=[go("go", tag="19,500")]),
)
