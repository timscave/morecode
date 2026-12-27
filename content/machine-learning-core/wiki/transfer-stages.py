"""Freeze the body and train the new head, then thaw the body with a smaller learning rate; and what a
batch normalisation layer's stored mean does when it is left in training mode."""

from visuals import Drawing, step

HEAD_RATE, BODY_RATE = 0.01, 0.001  # assumed: the body's is 10 times smaller
assert round(HEAD_RATE / BODY_RATE) == 10

# A batch normalisation layer keeps a running mean: new = (1 − m) × old + m × the batch's, m = 0.1.
M, OLD, NEW = 0.1, 0.40, 0.55  # assumed means of the old photos and of the new variety's
running = OLD
for _ in range(10):
    running = (1 - M) * running + M * NEW
assert round(running, 2) == 0.50 and round((running - OLD) / (NEW - OLD), 2) == 0.65

g = Drawing(
    [
        {"id": "photo", "text": "photo", "x": 0, "y": 1},
        {"id": "body", "text": "body", "x": 1, "y": 1},
        {"id": "head", "text": "head", "x": 2, "y": 1},
    ],
    [("photo", "body"), ("body", "head")],
    directed=True,
)
step(
    "The new head starts at random, so its first gradients are large and say little.",
    g.draw(open="head", labels={"body": "pretrained", "head": "random"}),
)
step(
    "Stage 1: the body is frozen, and only the head trains, with η = 0.01 (assumed).",
    g.draw(now="head", labels={"body": "frozen", "head": "η = 0.01"}),
)
step(
    "In PyTorch frozen weights do not stop batch norm moving its mean: call eval() on those layers.",
    g.draw(now="head", open="body", labels={"body": "BN: inference", "head": "η = 0.01"}),
)
step(
    "Stage 2, once the head has converged: thaw the body, η = 0.001 (assumed), 10 times smaller.",
    g.draw(now=["body", "head"], labels={"body": "η = 0.001", "head": "η = 0.01"}),
)
