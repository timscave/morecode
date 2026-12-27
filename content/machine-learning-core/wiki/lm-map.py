"""The map of the section: a gardener's question on Leafline becomes tokens, the model reads them
and writes an answer one token at a time."""

from visuals import at, go, scene, step

s = scene(wide=(680, 150), narrow=(340, 430))
PARTS = [
    ("gardener", "phone", "Gardener", 50, None),
    ("tokenizer", "table", "Tokenizer", 230, None),
    ("model", "server", "Language model", 420, None),
    ("answer", "file", "Answer", 590, None),
]
for i, (id, icon, name, x, size) in enumerate(PARTS):
    wide = at(x, 60, size=size, badge=(-20 if id == "answer" else 0, -46))
    narrow = at(50, 40 + i * 116, size=size, beside=True, badge=(210, 0))
    s.part(id, icon, wide, narrow, name=name)
s.wire("ask", "gardener", "tokenizer")
s.wire("tokens", "tokenizer", "model")
s.wire("write", "model", "answer")

step(
    "A gardener asks **Leafline**: “Why are my courgettes wilting?”",
    s.draw(now=["gardener", "ask"], moves=[go("ask", tag="question")]),
)
step(
    "The **tokenizer** cuts the question into tokens and gives each its number, its id.",
    s.draw(now=["tokenizer", "tokens"], badges={"tokenizer": "tokens, ids"}, moves=[go("tokens", tag="ids")]),
)
step(
    "The **language model** turns each id into a vector, and each token looks at the tokens before it.",
    s.draw(now="model", badges={"model": "attention"}),
)
step(
    "It writes the answer one token at a time, each picked after reading all the tokens so far.",
    s.draw(now=["write", "answer"], badges={"answer": "about 200 tokens"}, moves=[go("write", tag="token")]),
)
step(
    "The gardener reads the answer: about 150 words.",
    s.draw(now="answer", badges={"answer": ("sent", "done")}),
)
