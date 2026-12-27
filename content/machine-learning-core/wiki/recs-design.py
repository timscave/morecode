"""The whole design of Clipmere's home page: four sources and a ranking model within 200 ms, a log of what was shown,
where and whether at random, and survey answers joined to it, which train the next models each day."""

from visuals import at, column, scene, still

s = scene(wide=(690, 300), narrow=(340, 480))
s.part("users", "phone", at(50, 60), at(70, 40), name="Users")
s.part("home", "server", at(240, 60), at(260, 40), name="Home page")
s.part("rank", "server", at(430, 60), at(260, 160), name="Ranking")
s.part("train", "file", at(620, 60), at(260, 400), name="Daily training")
s.part("tower", "server", at(50, 210), at(76, 280), name="Video tower")
s.part("sources", "block", at(240, 210, size=(130, 56)), at(76, 160, size=(132, 56)), name="4 sources")
s.part("log", "table", at(430, 210, value=(0, 66)), at(260, 280, value=(-95, -28)), name="Shown log")
s.part("survey", "person", at(620, 210), at(70, 400), name="Surveys")
s.wire("ask", "users", "home")
s.wire("find", "sources", "home", narrow={"points": [(150, 160), (180, 160), (180, 66), (226, 66)]})
s.wire("score", "home", "rank", narrow={})
s.wire("write", "home", "log", points=[(270, 118), (270, 150), (430, 150), (430, 178)], narrow={"points": [(292, 40), (320, 40), (320, 280), (300, 280)]})
s.wire("vectors", "tower", "sources", narrow={})
s.wire("answer", "survey", "log", narrow={"points": [(107, 400), (180, 400), (180, 280), (220, 280)]})
s.wire("learn", "log", "train", points=[(450, 178), (450, 140), (620, 140), (620, 118)], narrow={})
s.wire("ship", "train", "rank", narrow={"points": [(288, 400), (335, 400), (335, 160), (294, 160)]})
still(
    "Sources and a ranking answer in 200 ms; the log of what was shown, and surveys, train the next.",
    column(s.draw(now=["ask", "find", "score"], values={"sources": "800 videos", "log": "place, random?"})),
)
