"""Two ways to read a sentence: a recurrent network passes one state from word to word, so the last
state has to hold the whole question; attention lets the last word look at every word directly."""

from visuals import column, graph, still

WORDS = ["cover", "the", "basil", "before", "frost"]
STATES = ["h1", "h2", "h3", "h4", "h5"]
WRITTEN = {"h1": "h₁", "h2": "h₂", "h3": "h₃", "h4": "h₄", "h5": "h₅", "out": "frost′"}

one = graph(
    {**{w: (i, 0) for i, w in enumerate(WORDS)}, **{h: (i, 2) for i, h in enumerate(STATES)}},
    [(w, h) for w, h in zip(WORDS, STATES)] + list(zip(STATES, STATES[1:])),
    directed=True,
)
LOOK = "out"
every = graph(
    {**{w: (i, 0) for i, w in enumerate(WORDS)}, LOOK: (4, 2)},
    [(w, LOOK) for w in WORDS],
    directed=True,
)
for drawing in (one, every):
    for node in drawing.nodes:
        node["text"] = WRITTEN.get(node["id"], node["text"])  # ids are plain letters
assert len(one.edges) == 2 * len(WORDS) - 1  # basil goes into h₃, which is passed on twice
assert len(every.edges) == len(WORDS)  # every word one step from the last

still(
    "A recurrent network passes one state on: by h₅, basil has been passed on twice. With attention the last word looks at each word directly.",
    column(one.draw(now="h5", open=[(a, b) for a, b in zip(STATES, STATES[1:])]), title="One state, passed on"),
    column(every.draw(now=LOOK, open=[(w, LOOK) for w in WORDS]), title="A look at every word"),
)
