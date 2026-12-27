"""Four activations a hidden neuron may use, each drawn on the same axes."""

import math

from visuals import column, line, plot, still


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def gelu(z):
    """z times the chance that a standard normal number is below z."""
    return z * (1 + math.erf(z / math.sqrt(2))) / 2


FUNCTIONS = {"σ": sigmoid, "tanh": math.tanh, "ReLU": lambda z: max(z, 0), "GELU": gelu}
assert sigmoid(0) == 0.5 and math.tanh(0) == 0 and gelu(0) == 0
assert round(gelu(-0.75), 2) == -0.17 and min(gelu(-3 + i / 100) for i in range(600)) > -0.18
AXES = ("z", -3, 3), ("output", -1, 3)


def one(name):
    return plot(*AXES, lines=[line(FUNCTIONS[name], name=name, mark="now")])


still(
    "σ stays between 0 and 1, tanh between −1 and 1; ReLU and GELU grow with z above 0.",
    column(one("σ"), one("tanh"), title="Between two values"),
    column(one("ReLU"), one("GELU"), title="Growing above 0"),
)
