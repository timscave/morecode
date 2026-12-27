"""Three boxes to choose from: softmax turns a visitor's three scores into three chances that add up
to 1."""

import math

from visuals import bars, step

BOXES = ["Classic", "Veggie", "Quick"]
SCORES = [1.2, 2.0, 0.4]  # the model's score z for each box, for one visitor


def softmax(scores):
    powers = [math.exp(z) for z in scores]
    total = sum(powers)
    return powers, total, [p / total for p in powers]


powers, total, chances = softmax(SCORES)
assert [round(p, 2) for p in powers] == [3.32, 7.39, 1.49] and round(total, 2) == 12.20
assert [round(c, 2) for c in chances] == [0.27, 0.61, 0.12] and abs(sum(chances) - 1) < 1e-12
# Adding the same number to every score changes no chance.
assert all(abs(a - c) < 1e-12 for a, c in zip(chances, softmax([z + 5 for z in SCORES])[2]))
best = max(range(3), key=lambda k: chances[k])
assert best == max(range(3), key=lambda k: SCORES[k]) == 1


def drawn(values, texts, now=None, done=None):
    marks = [("done" if k == done else "now" if k == now else None) for k in range(3)]
    return bars(*[(f"{name} box", v, t, None, m) for name, v, t, m in zip(BOXES, values, texts, marks)])


step(
    "A visitor of Potlark gets one score z for each of the three boxes, from three weighted sums.",
    drawn(SCORES, [f"z = {z}" for z in SCORES]),
)
step(
    "Softmax takes e to the power of each score: e^1.2 = 3.32, e^2.0 = 7.39, e^0.4 = 1.49, all above 0.",
    drawn(powers, [f"{p:.2f}" for p in powers]),
)
step(
    "Each is divided by their sum, 3.32 + 7.39 + 1.49 = **12.20**: 0.27, 0.61 and 0.12, which add up to 1.",
    drawn(chances, [f"{c:.2f}" for c in chances], now=1),
)
step(
    "The answer is the box with the largest chance, **Veggie**: 0.61, and it had the largest score.",
    drawn(chances, [f"{c:.0%}" for c in chances], done=best),
)
