"""A network trained elsewhere on about a million photos gets a new last layer for the 300 photos of
Pomwick's new variety. The sizes are those of a ResNet-50, as torchvision lists it."""

from visuals import Drawing, step

FEATURES = 2048  # what the body gives, after pooling each map to one number
OLD_CLASSES, GRADES = 1000, 3
TOTAL = 25_557_032  # the parameters of the whole network, in torchvision's list
old_head = FEATURES * OLD_CLASSES + OLD_CLASSES
body = TOTAL - old_head
new_head = FEATURES * GRADES + GRADES
assert (old_head, body, new_head) == (2_049_000, 23_508_032, 6_147)
share = new_head / (body + new_head)
assert round(share * 100, 2) == 0.03 and body + new_head == 23_514_179

NODES = [
    {"id": "photo", "text": "photo", "x": 0, "y": 1},
    {"id": "body", "text": "body", "x": 1, "y": 1},
    {"id": "old", "text": "old head", "x": 2, "y": 0},
    {"id": "new", "text": "new head", "x": 2, "y": 2},
]
g = Drawing(NODES, [("photo", "body"), ("body", "old")], directed=True)
g2 = Drawing(NODES, [("photo", "body"), ("body", "old"), ("body", "new")], directed=True)

step(
    "Trained by someone else on about a million photos of 1,000 kinds of things: a body and a head.",
    g.draw(done=["body", "old"], labels={"body": "23,508,032", "old": "2,049,000", "new": "not there yet"}),
)
step(
    "Pomwick cuts the head off. The body turns any photo into 2,048 numbers.",
    g.draw(done="body", bad="old", labels={"body": "23,508,032", "old": "cut off", "new": "not there yet"}),
)
step(
    "A new head for 3 grades: 2,048 × 3 + 3 = 6,147 numbers, set at random.",
    g2.draw(done="body", now="new", labels={"body": "23,508,032", "old": "cut off", "new": "6,147"}),
)
step(
    "Training the new head on 300 photos changes 6,147 numbers: 0.03% of the network's 23,514,179.",
    g2.draw(done="body", now=["new", ("body", "new")], labels={"body": "not changed", "old": "cut off", "new": "6,147"}),
)
