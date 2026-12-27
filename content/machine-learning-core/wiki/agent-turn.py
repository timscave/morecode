"""One turn of an agent: the model only writes text that asks for a tool. The program checks the
text, runs the tool, and puts the result back in the text. The model's words are written for this
lesson; a real model words its request in its own way."""

from visuals import at, go, scene, step

s = scene(wide=(680, 150), narrow=(340, 470))
s.part("program", "server", at(330, 70, badge=(0, -46)), at(170, 200, badge=(95, -10)), name="Tidewell's program")
s.part("model", "server", at(90, 70, badge=(0, -46)), at(170, 60, badge=(95, -10)), name="Language model")
s.part("parts", "database", at(600, 70, badge=(0, -46)), at(170, 340, badge=(95, -10)), name="Parts system")
s.wire("text", "program", "model", narrow={"shift": 0})
s.wire("run", "program", "parts")

step(
    "The program sends the model one text: instructions, the tools' descriptions and the question.",
    s.draw(now=["text", "model"], badges={"program": "2,000 tokens"}, moves=[go("text", tag="the text")]),
)
step(
    "The model writes text, and nothing else: a request, `check_part` with `TW-30418`. It runs nothing.",
    s.draw(now=["text", "program"], back="text", badges={"model": "writes a request"}, moves=[go("-text", tag="check_part")]),
)
step(
    "The program checks the request: a tool that exists, inputs that fit, and allowed for this user.",
    s.draw(now="program", badges={"program": ("checks it", "now")}),
)
step(
    "Only then does the program run the tool, here on the parts system.",
    s.draw(now=["run", "parts"], moves=[go("run", tag="TW-30418?")]),
)
step(
    "The result comes back to the program, not to the model: in stock, €38.",
    s.draw(now=["run", "program"], back="run", badges={"parts": "in stock, €38"}, moves=[go("-run", tag="in stock")]),
)
step(
    "The program adds the result to the text and sends it all again. The model reads it, and writes the answer.",
    s.draw(now=["text", "model"], badges={"program": "2,500 tokens", "model": ("reads it", "done")}, moves=[go("text", tag="text + result")]),
)
