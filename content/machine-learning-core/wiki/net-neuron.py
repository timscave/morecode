"""One neuron of Pomwick's network: two inputs times their weights, a sum with the bias, and ReLU."""

from visuals import Drawing, step

W, B = (0.5, -1), -1  # the weights and the bias of the neuron h₁ of `backprop`


def relu(z):
    return max(z, 0)


def signed(v):
    """A number as the page writes it, with a true minus."""
    return f"{v:g}".replace("-", "−")


# A node's id is plain letters; its text is how the page writes it.
NODES = {"x1": ("x₁", 0, 0), "x2": ("x₂", 0, 2), "z": ("z", 2, 1), "h": ("h", 7, 1)}
g = Drawing([{"id": k, "text": t, "x": x, "y": y} for k, (t, x, y) in NODES.items()], [("x1", "z"), ("x2", "z"), ("z", "h")], directed=True)
WEIGHTS = {("x1", "z"): f"× {signed(W[0])}", ("x2", "z"): f"× {signed(W[1])}", ("z", "h"): "ReLU"}


def neuron(x):
    products = [w * v for w, v in zip(W, x)]
    z = sum(products) + B
    return products, z, relu(z)


# Apple 118: sugar 15 °Brix and firmness 6 kg, against a target of 13 °Brix and 7 kg.
apple = (15 - 13, 6 - 7)
products, z, h = neuron(apple)
assert apple == (2, -1) and products == [1, 1] and z == 1 and h == 1
# Apple 205: sugar 12 °Brix and firmness 8 kg.
other = (12 - 13, 8 - 7)
products2, z2, h2 = neuron(other)
assert other == (-1, 1) and products2 == [-0.5, -1] and z2 == -2.5 and h2 == 0

inputs = {"x1": signed(apple[0]), "x2": signed(apple[1])}
step(
    "Apple 118 comes in as x₁ = 2 (°Brix of sugar over the target) and x₂ = −1 (kg of firmness).",
    g.draw(now=["x1", "x2"], labels=WEIGHTS | inputs),
)
step(
    "Each input is multiplied by its weight: 2 × 0.5 = 1, and −1 × −1 = 1.",
    g.draw(now=[("x1", "z"), ("x2", "z")], labels=WEIGHTS | inputs),
)
step(
    "The products are added up with the bias, b = −1: z = 1 + 1 − 1 = 1.",
    g.draw(now="z", labels=WEIGHTS | inputs | {"z": signed(z)}),
)
step(
    "The activation, here ReLU, keeps z when it is above 0 and gives 0 otherwise: h = 1.",
    g.draw(now="h", done="z", labels=WEIGHTS | inputs | {"z": signed(z), "h": signed(h)}),
)
step(
    "Apple 205 is at −1 and 1: z = −0.5 − 1 − 1 = −2.5, below 0, so the neuron gives h = 0.",
    g.draw(
        now="h",
        labels=WEIGHTS | {"x1": signed(other[0]), "x2": signed(other[1]), "z": signed(z2), "h": signed(h2)},
    ),
)
