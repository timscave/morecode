"""A question about the leave policy: asked of the model alone it gets a likely-sounding number, and
with the policy found first and given to the model, the right one with its source. The model's
answers are written for this lesson."""

from visuals import at, go, scene, step

s = scene(wide=(680, 270), narrow=(340, 410))
s.part("engineer", "phone", at(60, 70, badge=(0, -46)), at(170, 50, badge=(95, -10)), name="Engineer")
s.part("assistant", "server", at(330, 70, badge=(0, -46)), at(170, 170, badge=(95, -10)), name="Assistant")
s.part("model", "server", at(600, 70, badge=(0, -46)), at(260, 310, badge=(-90, 10)), name="Language model")
s.part("index", "database", at(330, 210, badge=(100, -20)), at(70, 310, badge=(0, 72)), name="Search index")
s.wire("ask", "engineer", "assistant")
s.wire("search", "assistant", "index", narrow={"shift": (-20, 0)})
s.wire("prompt", "assistant", "model", narrow={"shift": (20, 0)})

step(
    "An engineer asks the assistant: “How many days of annual leave carry over?”",
    s.draw(now=["ask", "assistant"], moves=[go("ask", tag="carry over?")]),
)
step(
    "Asked alone, the model writes a likely number: 10 days (made up). Tidewell's policy says 8.",
    s.draw(now="prompt", bad="model", badges={"model": ("10 days", "bad")}, moves=[go("prompt", tag="question")]),
)
step(
    "With retrieval, the assistant searches Tidewell's texts first: the leave policy, §2, comes back.",
    s.draw(now=["search", "index"], badges={"index": "leave policy §2"}, moves=[go("search", "-search", tag="carry over leave")]),
)
step(
    "The model gets the question and §2, and answers from it: 8 days, used by 31 March, citing §2.",
    s.draw(now=["prompt", "model"], badges={"model": ("8 days [§2]", "done")}, moves=[go("prompt", tag="question + §2")]),
)
step(
    "The answer comes back with its source, so the engineer can open §2 and read it.",
    s.draw(now=["ask", "engineer"], back="ask", badges={"engineer": ("8 days, §2", "done")}, moves=[go("-ask", tag="8 days [§2]")]),
)
