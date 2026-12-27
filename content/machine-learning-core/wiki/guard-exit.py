"""The same injection with no way out: the model is fooled as before, but the program checks the
answer before it is shown and removes a picture or link that points outside Tidewell. The
model's answer is made up for the lesson."""

from visuals import at, go, scene, step

s = scene(wide=(680, 270), narrow=(340, 470))
s.part("assistant", "server", at(100, 70, badge=(0, -46)), at(80, 70, badge=(0, -46)), name="Assistant")
s.part("check", "shield", at(340, 70, badge=(0, -46)), at(260, 70, badge=(0, -46)), name="Answer check")
s.part("chat", "browser", at(590, 70, badge=(0, -46)), at(260, 230, badge=(-90, 0)), name="Engineer's chat")
s.part("site", "server", at(590, 210, badge=(0, -46)), at(80, 230, badge=(0, -46)), name="tracker.example")
s.wire("write", "assistant", "check")
s.wire("show", "check", "chat")
s.wire("load", "chat", "site")

step(
    "The same note, the same model: it follows the order, and its answer ends with the picture's address.",
    s.draw(now=["write", "check"], bad="assistant", badges={"assistant": ("obeys", "bad")}, moves=[go("write", tag="answer + picture")]),
)
step(
    "The program checks the answer before it is shown: pictures and links may point to Tidewell's own addresses only.",
    s.draw(now="check", badges={"check": ("picture removed", "now")}),
)
step(
    "The chat window gets text only, so it makes no request to tracker.example. Nothing leaves.",
    s.draw(now=["show", "chat"], hidden="load", done="chat", badges={"chat": ("text only", "done")}, moves=[go("show", tag="text")]),
)
step(
    "The model was still fooled, and its text may mislead. The check limits where that can reach.",
    s.draw(bad="assistant", hidden="load", badges={"assistant": ("still fooled", "bad"), "chat": "text only"}),
)
