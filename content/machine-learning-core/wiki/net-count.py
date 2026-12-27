"""The parameters of Pomwick's grading network, counted layer by layer: 8 measures, two hidden
layers of 16, and 3 grades."""

from visuals import column, records, still

SIZES = [8, 16, 16, 3]  # the 8 measures of an apple, two hidden layers, the 3 grades
layers = [(a, b, a * b, b) for a, b in zip(SIZES, SIZES[1:])]
total = sum(w + b for _, _, w, b in layers)
assert [(w, b) for *_, w, b in layers] == [(128, 16), (256, 16), (48, 3)] and total == 467

rows = [[f"{a} → {n}", f"{w}", f"{bias}", f"{w + bias}"] for a, n, w, bias in layers]
rows.append(["all", f"{sum(l[2] for l in layers)}", f"{sum(l[3] for l in layers)}", f"{total}"])
assert rows[-1] == ["all", "432", "35", "467"]

still(
    "A weight for every input of every neuron, and a bias for each neuron: 467 in all.",
    column(records(["layer", "weights", "biases", "all"], rows, focus="all", now=3), title="8 measures, 16, 16, 3 grades"),
)
