"""One weight used twice: its slope is the sum of the slopes of its two uses."""

from visuals import Drawing, step

T = (2, 4)  # cold room 3, the last two hourly readings, °C
Y = 4  # what it read the hour after
w = 0.5


def predict(w):
    return w * T[0] + w * T[1]


def loss(w):
    return (predict(w) - Y) ** 2


yhat = predict(w)
dy = 2 * (yhat - Y)
uses = [dy * t for t in T]
assert yhat == 3 and loss(w) == 1 and dy == -2 and uses == [-4, -8] and sum(uses) == -12
e = 0.001
assert round((loss(w + e) - loss(w - e)) / (2 * e), 6) == -12
assert round(loss(w + e) - loss(w), 4) == -0.012

NODES = {"t1": ("t₁", 0, 0), "t2": ("t₂", 0, 2), "y": ("ŷ", 3, 1), "L": ("L", 6, 1)}
EDGES = [("t1", "y"), ("t2", "y"), ("y", "L")]
g = Drawing([{"id": k, "text": t, "x": x, "y": y} for k, (t, x, y) in NODES.items()], EDGES, directed=True)
base = {"t1": "2 °C", "t2": "4 °C", ("t1", "y"): "× w", ("t2", "y"): "× w"}

step("One weight, w = 0.5, is used twice: on cold room 3's last two readings, 2 °C and 4 °C.", g.draw(now=[("t1", "y"), ("t2", "y")], labels=base))
step("ŷ = 0.5 × 2 + 0.5 × 4 = 3 °C, and the room read 4 °C: the squared error is (3 − 4)² = 1.", g.draw(now="L", labels=base | {"y": "3 °C", "L": "1"}))
step("Back: the slope for ŷ is 2 × (3 − 4) = −2. The first use of w gets −2 × 2 = −4.", g.draw(now=("t1", "y"), labels=base | {"y": "slope −2", "L": "1", ("t1", "y"): "−4"}))
step("The second use gets −2 × 4 = −8.", g.draw(now=("t2", "y"), labels=base | {"y": "slope −2", "L": "1", ("t1", "y"): "−4", ("t2", "y"): "−8"}))
step("w's gradient is their sum, **−12**: raise w by 0.001 and the loss falls by 0.012.", g.draw(done=[("t1", "y"), ("t2", "y")], labels=base | {"y": "slope −2", "L": "1", ("t1", "y"): "−4", ("t2", "y"): "−8"}))
