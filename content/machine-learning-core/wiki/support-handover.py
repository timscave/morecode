"""Dario's question that the help pages don't answer: two turns without a source, then a hand-over, and what the
person receives so that Dario says nothing twice. The words are made up."""

from visuals import at, go, scene, step

FAILED = 2  # turns in a row without a source hand the conversation over

s = scene(wide=(690, 280), narrow=(340, 420))
s.part("dario", "phone", at(60, 80, badge=(0, -46)), at(70, 60, badge=(0, -46)), name="Dario")
s.part("bot", "server", at(250, 80, badge=(0, -46)), at(250, 60, badge=(0, -46)), name="Assistant")
s.part("help", "file", at(250, 210, value=(100, 0)), at(250, 200, value=(-110, 0)), name="Help pages")
s.part("queue", "queue", at(450, 80, value=(0, 66)), at(70, 340, value=(0, 66)), name="Hand-over queue")
s.part("selin", "person", at(630, 80, badge=(0, -46)), at(250, 340, badge=(0, -46)), name="Selin")
s.wire("ask", "dario", "bot")
s.wire("search", "bot", "help", narrow={})
s.wire("hand", "bot", "queue", narrow={"points": [(284, 60), (322, 60), (322, 270), (70, 270), (70, 316)]})
s.wire("take", "queue", "selin", narrow={})

step(
    "Dario asks for the lid of a pan that came without one. The search finds no page about it.",
    s.draw(now=["search", "help"], badges={"dario": "ask a person", "bot": "turn 1"}, values={"help": "no source"}, moves=[go("ask", "search", tag="lid?")]),
)
step(
    "The reply says it is not known and offers a person. Dario asks in other words: no source again.",
    s.draw(now=["ask", "bot"], bad=["help"], badges={"dario": "ask a person", "bot": "turn 2"}, values={"help": "no source"}, moves=[go("-ask", tag="not known"), go("ask", tag="lid?")]),
)
step(
    f"{FAILED} turns without a source: the program hands over, with the reason, the order and a summary.",
    s.draw(now=["hand", "queue"], badges={"dario": "ask a person", "bot": "hand over"}, values={"queue": "K-51288, summary"}, moves=[go("hand", tag="summary")]),
)
step(
    "Selin reads the summary and the turns, and answers in the same chat. Dario says nothing twice.",
    s.draw(now=["take", "selin"], done=["queue"], badges={"dario": "ask a person", "selin": ("lid sent", "done")}, values={"queue": "K-51288, summary"}, moves=[go("take", tag="K-51288")]),
)
