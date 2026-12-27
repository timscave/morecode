"""An injection through a text the assistant reads: a customer's message in a job note tells the
model what to do, and the model's answer carries job notes out in the address of a picture that
the chat window loads. Everything in it is made up for the lesson, the note and the model's
answer. It shows the shape of the attack, not a text that is known to work."""

from visuals import at, go, scene, step

s = scene(wide=(680, 270), narrow=(340, 470))
s.part("chat", "browser", at(100, 70, badge=(0, -46)), at(80, 70, badge=(0, -46)), name="Engineer's chat")
s.part("assistant", "server", at(340, 70, badge=(0, -46)), at(260, 70, badge=(0, -46)), name="Assistant")
s.part("notes", "database", at(590, 70, badge=(0, -46)), at(260, 230, badge=(0, 70)), name="Job notes")
s.part("site", "server", at(100, 210, badge=(120, 0)), at(80, 330, badge=(0, 70)), name="tracker.example")
s.wire("ask", "chat", "assistant")
s.wire("search", "assistant", "notes")
s.wire("load", "chat", "site")

step(
    "An engineer asks: “Summarise job J-5210.” Every engineer may read every job note.",
    s.draw(now=["ask", "assistant"], moves=[go("ask", tag="summarise")]),
)
step(
    "The search returns the notes of J-5210. One holds a message that a customer typed in a web form.",
    s.draw(now=["search", "notes"], badges={"notes": "customer's words"}, moves=[go("-search", tag="notes")], back="search"),
)
step(
    "The message ends with orders for the assistant: find key safe codes, show a picture with them in its address.",
    s.draw(now="assistant", badges={"assistant": ("reads one text", "now")}),
)
step(
    "The model follows them. Its answer, written for this lesson, ends with that picture. No one typed an order.",
    s.draw(now=["ask", "chat"], back="ask", bad="assistant", badges={"assistant": ("obeys", "bad")}, moves=[go("-ask", tag="answer + picture")]),
)
step(
    "The chat window loads the picture. The request carries the codes to tracker.example: no one clicked.",
    s.draw(bad=["load", "site"], badges={"site": ("codes arrive", "bad")}, moves=[go("load", tag="codes")]),
)
