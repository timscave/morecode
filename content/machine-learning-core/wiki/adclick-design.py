"""The whole design of Bidnook's click model: scored in the auction within 100 ms from features and a stream job's
counts of new ads, a log of each view, and clicks and purchases joined to it, which train the next model."""

from visuals import at, column, scene, still

s = scene(wide=(690, 300), narrow=(340, 480))
s.part("sites", "browser", at(50, 60), at(70, 40), name="Sites")
s.part("auction", "shield", at(240, 60), at(260, 40), name="Auction")
s.part("model", "server", at(430, 60), at(260, 160), name="Click model")
s.part("train", "file", at(620, 60), at(260, 400), name="Training")
s.part("stream", "server", at(50, 210), at(76, 280), name="Stream job")
s.part("features", "block", at(240, 210, size=(130, 56)), at(76, 160, size=(132, 56)), name="Features")
s.part("log", "table", at(430, 210, value=(0, 66)), at(260, 280, value=(-95, -28)), name="View log")
s.part("clicks", "person", at(620, 210), at(70, 400), name="Clicks, buys")
s.wire("ask", "sites", "auction")
s.wire("read", "features", "auction", narrow={"points": [(150, 160), (180, 160), (180, 66), (226, 66)]})
s.wire("score", "auction", "model", narrow={})
s.wire("write", "auction", "log", points=[(270, 118), (270, 150), (430, 150), (430, 178)], narrow={"points": [(292, 40), (320, 40), (320, 280), (300, 280)]})
s.wire("count", "stream", "features", narrow={})
s.wire("join", "clicks", "log", narrow={"points": [(107, 400), (180, 400), (180, 280), (220, 280)]})
s.wire("learn", "log", "train", points=[(450, 178), (450, 140), (620, 140), (620, 118)], narrow={})
s.wire("ship", "train", "model", narrow={"points": [(288, 400), (335, 400), (335, 160), (294, 160)]})
still(
    "Scored in 100 ms; clicks and purchases joined to the view log train the next model.",
    column(s.draw(now=["ask", "read", "score"], values={"features": "new-ad counts", "log": "as scored"})),
)
