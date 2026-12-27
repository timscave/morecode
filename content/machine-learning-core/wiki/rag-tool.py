"""Search as a tool: the model asks for a search, reads what comes back, and asks for a second one
that it could only write after the first. The model's words are written for this lesson."""

from visuals import at, go, scene, step

s = scene(wide=(680, 150), narrow=(340, 400))
s.part("engineer", "phone", at(60, 60, badge=(110, -40)), at(170, 50, badge=(95, -10)), name="Engineer")
s.part("model", "server", at(330, 60, badge=(0, -46)), at(170, 190, badge=(95, -10)), name="Language model")
s.part("search", "database", at(600, 60, badge=(0, -46)), at(170, 330, badge=(95, -10)), name="Search tool")
s.wire("ask", "engineer", "model")
s.wire("call", "model", "search")

step(
    "An engineer asks: “Aurora 9 shows E-417. What do I fit, and how?” The model may call search.",
    s.draw(now=["ask", "model"], moves=[go("ask", tag="E-417, fix?")]),
)
step(
    "It writes its first search from the question: the fault code and the model.",
    s.draw(now=["call", "search"], moves=[go("call", tag="E-417 Aurora 9")]),
)
step(
    "Back comes bulletin 31: fit the defrost sensor TW-30418. The question did not name that part.",
    s.draw(now=["call", "model"], back="call", badges={"model": "bulletin 31"}, moves=[go("-call", tag="TW-30418")]),
)
step(
    "So it searches again, for what the first result named: how to fit TW-30418.",
    s.draw(now=["call", "search"], badges={"model": "bulletin 31"}, moves=[go("call", tag="TW-30418 fitting")]),
)
step(
    "Back comes manual A9 §9, 6 steps. Now it answers from both chunks, citing each.",
    s.draw(now=["ask", "engineer"], back="ask", badges={"engineer": ("bulletin 31, §9", "done")}, moves=[go("-call", "-ask", tag="answer")]),
)
