"""Two layers without an activation are one layer: the network's output is a straight line of its
input. With ReLU between them, the same weights bend it."""

from visuals import line, plot, step

# One input x, how far an apple's sugar is from the target (°Brix). Two hidden neurons, one output.
W1, B1 = (2, -1), (-2, -1)  # h₁ = 2x − 2, h₂ = −x − 1
V, C = (1, 1), 2  # ŷ = h₁ + h₂ + 2
AXES = ("x (sugar − 13)", -3, 3), ("output", -5, 7)
XS = [-3 + i / 4 for i in range(25)]


def hidden(x, act=lambda z: z):
    return [act(w * x + b) for w, b in zip(W1, B1)]


def output(x, act=lambda z: z):
    return sum(v * h for v, h in zip(V, hidden(x, act))) + C


def relu(z):
    return max(z, 0)


# Without an activation, the two layers work out to one: ŷ = (1·2 + 1·(−1))x + (1·(−2) + 1·(−1) + 2).
w = sum(v * w1 for v, w1 in zip(V, W1))
b = sum(v * b1 for v, b1 in zip(V, B1)) + C
assert (w, b) == (1, -1)
assert all(output(x) == w * x + b for x in XS)
# With ReLU it is flat at 2 from −1 to 1, and rises on both sides: no straight line does that.
assert [output(x, relu) for x in (-3, -1, 0, 1, 3)] == [4, 2, 2, 2, 6]


def lines(act=None, out=True, mark="now"):
    a = act or (lambda z: z)
    found = [line(lambda x, j=j: hidden(x, a)[j], name=("h₁", "h₂")[j]) for j in (0, 1)]
    if out:
        # Drawn from the right to the left, so that its name is at the left end, clear of h₁'s.
        found.append(line([(x, output(x, a)) for x in reversed(XS)], name="ŷ", mark=mark))
    return found


step("Layer 1 without an activation: h₁ = 2x − 2 and h₂ = −x − 1, two straight lines.", plot(*AXES, lines=lines(out=False)))
step("Layer 2 adds them up with a bias: ŷ = h₁ + h₂ + 2.", plot(*AXES, lines=lines()))
step("Worked out, ŷ = x − 1: one straight line, which one layer with w = 1 and b = −1 gives too.", plot(*AXES, lines=lines(mark="bad")))
step("Now ReLU after layer 1: each line is cut to 0 where it was below 0.", plot(*AXES, lines=lines(relu, out=False)))
step("The same weights give ŷ = 2 from x = −1 to 1, rising on both sides: a line that bends.", plot(*AXES, lines=lines(relu)))
