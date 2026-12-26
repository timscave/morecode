"""A network as the lessons of Deep learning draw it: an apple's measures go in on the left, through
two hidden layers, to a chance for each grade on the right."""

from visuals import Drawing, column, still

LAYERS = [["x₁", "x₂", "x₃"], ["h"] * 3, ["h"] * 3, ["E", "S", "J"]]
COLUMNS = [0, 2, 4, 6]
nodes, ids = [], []
for n, (layer, x) in enumerate(zip(LAYERS, COLUMNS)):
    ids.append([f"n{n}{i}" for i in range(len(layer))])
    nodes += [{"id": f"n{n}{i}", "text": t, "x": x, "y": 2 * i} for i, t in enumerate(layer)]
edges = [(a, b) for left, right in zip(ids, ids[1:]) for a in left for b in right]
assert len(nodes) == 12 and len(edges) == 27
g = Drawing(nodes, edges, directed=True)
labels = {"n00": "sugar", "n01": "firmness", "n02": "red share"}
still(
    "Measures in, two hidden layers of 3, and out a chance for export (E), shop (S) and juice (J).",
    column(g.draw(now=ids[3], labels=labels)),
)
