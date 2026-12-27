"""The whole design of Paywren's check: features from a stream and a nightly job, a model and two thresholds within
100 ms, a log of what was read, and labels from the banks that train the next model each week."""

from visuals import at, column, scene, still

s = scene(wide=(690, 300), narrow=(340, 480))
s.part("shops", "browser", at(50, 60), at(70, 40), name="Shops")
s.part("check", "shield", at(240, 60), at(260, 40), name="Check")
s.part("model", "server", at(430, 60), at(260, 160), name="Model")
s.part("train", "file", at(620, 60), at(260, 400), name="Weekly training")
s.part("stream", "server", at(50, 210), at(76, 280), name="Stream job")
s.part("online", "block", at(240, 210, size=(130, 56)), at(76, 160, size=(132, 56)), name="Features")
s.part("log", "table", at(430, 210, value=(0, 66)), at(260, 280, value=(-95, -28)), name="Payment log")
s.part("bank", "key", at(620, 210), at(70, 400), name="Banks: disputes")
s.wire("send", "shops", "check")
s.wire("read", "online", "check", narrow={"points": [(150, 160), (180, 160), (180, 66), (226, 66)]})
s.wire("score", "check", "model", narrow={})
s.wire("write", "check", "log", points=[(270, 118), (270, 150), (430, 150), (430, 178)], narrow={"points": [(292, 40), (320, 40), (320, 280), (300, 280)]})
s.wire("keep", "stream", "online", narrow={})
s.wire("dispute", "bank", "log", narrow={"points": [(107, 400), (180, 400), (180, 280), (220, 280)]})
s.wire("learn", "log", "train", points=[(450, 178), (450, 140), (620, 140), (620, 118)], narrow={})
s.wire("ship", "train", "model", narrow={"points": [(288, 400), (335, 400), (335, 160), (294, 160)]})
still(
    "Answered in 100 ms from features and a model; disputes, joined to the log, train the next one.",
    column(s.draw(now=["send", "read", "score"], values={"online": "10 min, nightly", "log": "as read"})),
)
