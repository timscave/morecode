"""The map of the section: an engineer's question to Tidewell's assistant is searched in the
company's own texts, answered by a language model with its sources, and may lead to an action."""

from visuals import at, go, scene, step

s = scene(wide=(680, 270), narrow=(340, 480))
s.part("engineer", "phone", at(60, 70), at(170, 50), name="Engineer")
s.part("assistant", "server", at(330, 70, badge=(0, -46)), at(170, 160, badge=(95, -10)), name="Assistant")
s.part("model", "server", at(600, 70, badge=(0, -46)), at(260, 290, badge=(-90, 10)), name="Language model")
s.part("index", "database", at(330, 210, badge=(100, -20)), at(70, 290, badge=(0, 72)), name="Search index")
s.part("order", "file", at(600, 210, badge=(-100, -30)), at(260, 410, badge=(-110, 0)), name="Parts order")
s.wire("ask", "engineer", "assistant")
s.wire("search", "assistant", "index", narrow={"shift": (-20, 0)})
s.wire("prompt", "assistant", "model", narrow={"shift": (20, 0)})
s.wire("act", "model", "order")

step(
    "An engineer asks the **assistant**: “E-417 on an Aurora 9, what do I fit?”",
    s.draw(now=["ask", "assistant"], moves=[go("ask", tag="E-417?")]),
)
step(
    "It searches Tidewell's manuals and past job notes first: **bulletin 31** comes back.",
    s.draw(now=["search", "index"], badges={"index": "bulletin 31"}, moves=[go("search", "-search", tag="E-417")]),
)
step(
    "The **language model** gets the question with what was found, and answers from it, citing it.",
    s.draw(now=["prompt", "model"], badges={"model": ("fit TW-30418", "done")}, moves=[go("prompt", tag="+ bulletin 31")]),
)
step(
    "It may also act through a tool, such as ordering the part. Over €250, a manager says yes first.",
    s.draw(now=["act", "order"], badges={"order": "waits for a yes"}, moves=[go("act", tag="order")]),
)
