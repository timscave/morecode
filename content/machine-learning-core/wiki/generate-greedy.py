"""Greedy decoding, the likeliest token at each step, does not give the likeliest text. The first
two tokens of an answer to “Will my tomatoes survive tonight's frost?”, with made-up shares: the
share of a text is the product of the shares of its tokens."""

from visuals import column, graph, still

FIRST = {"Yes": 0.5, "Only": 0.3, "No": 0.2}  # made up
THEN = {"Yes": {"comma": 0.4, "stop": 0.3, "but": 0.3}, "Only": {"if": 0.9, "with": 0.1}}
SHOWN = {"start": "·", "comma": ",", "stop": "."}  # what a node shows, where its id can't be the token: · is where the answer starts

texts = {(a, b): FIRST[a] * share for a, after in THEN.items() for b, share in after.items()}
greedy_first = max(FIRST, key=FIRST.get)
greedy = (greedy_first, max(THEN[greedy_first], key=THEN[greedy_first].get))
best = max(texts, key=texts.get)
assert greedy == ("Yes", "comma") and round(texts[greedy], 2) == 0.20
assert best == ("Only", "if") and round(texts[best], 2) == 0.27
# A beam of 2 keeps Yes and Only after the first step, so it finds “Only if”.
beam = sorted(FIRST, key=FIRST.get, reverse=True)[:2]
assert max((t for t in texts if t[0] in beam), key=texts.get) == best

# No sits between Yes and Only, so that no arrow crosses the labels beside Yes and Only.
PLACES = {"start": (3, 0), "Yes": (1.5, 1), "No": (3.5, 1), "Only": (5.5, 1),
          "comma": (0, 2), "stop": (1.5, 2), "but": (3, 2), "if": (5.5, 2), "with": (7, 2)}
EDGES = [("start", a) for a in FIRST] + [(a, b) for a, after in THEN.items() for b in after]
tree = graph(PLACES, EDGES, directed=True)
labels = {a: f"{s}" for a, s in FIRST.items()}  # a first token's share, beside it
labels |= {b: f"{s}" for after in THEN.values() for b, s in after.items()}  # a second token's share, under it
labels |= {"comma": "0.4: 0.20", "if": "0.9: 0.27"}  # and the share of the two-token text
# Only itself has no mark: its badge would touch its label.
picture = tree.draw(open=["Yes", "comma", ("start", "Yes"), ("Yes", "comma")], done=["if", ("start", "Only"), ("Only", "if")], labels=labels)
for node in picture["nodes"]:
    node["text"] = SHOWN.get(node["id"], node["text"])

still(
    "Each share is after the tokens before it; after a colon, the whole text's. Greedy: 0.5 × 0.4 = 0.20. “Only if” is likelier: 0.3 × 0.9 = 0.27. Made-up shares.",
    column(
        picture,
        title="The first two tokens of an answer, from ·",
    ),
)
