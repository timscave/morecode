"""Weight decay in Adam, as L2 in the gradient and apart from it (AdamW), on two weights that both start at 1:
a gets no gradient from the loss, b gets −5 and +5 in turn (made up, to give it a large gradient). η = 0.01."""

import math

from visuals import column, records, still

ETA, B1, B2, EPS, STEPS = 0.01, 0.9, 0.999, 1e-8, 100


def run(kind, decay, loss_gradient):
    """kind "l2": g ← g + λ w, then the Adam step. kind "adamw": w ← w − η λ w, then the Adam step of g alone."""
    w, m, v, path = 1.0, 0.0, 0.0, [1.0]
    for t in range(1, STEPS + 1):
        g = loss_gradient(t) + (decay * w if kind == "l2" else 0.0)
        m, v = B1 * m + (1 - B1) * g, B2 * v + (1 - B2) * g * g
        if kind == "adamw":
            w -= ETA * decay * w
        w -= ETA * (m / (1 - B1**t)) / (math.sqrt(v / (1 - B2**t)) + EPS)
        path.append(w)
    return path


none = lambda t: 0.0
alternate = lambda t: 5.0 * (-1) ** t

a_l2, a_l2_small = run("l2", 0.1, none), run("l2", 0.01, none)
a_w, a_w_small = run("adamw", 0.1, none), run("adamw", 0.01, none)
b_l2, b_w, b_none = run("l2", 0.1, alternate), run("adamw", 0.1, alternate), run("l2", 0.0, alternate)

# With L2 in Adam, the size of λ hardly matters for a: the gradient λw is divided by its own size.
assert max(abs(x - y) for x, y in zip(a_l2, a_l2_small)) < 1e-6
# Each step is η at first and shorter later, as the average of g² (β₂ = 0.999) remembers the larger gradients of before.
a_steps = [x - y for x, y in zip(a_l2, a_l2[1:])]
assert [round(a_steps[i], 4) for i in (0, 9, 89)] == [0.01, 0.0099, 0.0052]
assert [round(p[1], 3) for p in (a_l2, a_w, a_w_small)] == [0.99, 0.999, 1.0]  # the first step: η for L2, ηλw for AdamW
assert [round(p[-1], 3) for p in (a_l2, a_w, a_w_small)] == [0.224, 0.905, 0.99]
assert abs(a_w[-1] - (1 - ETA * 0.1) ** STEPS) < 1e-12 and abs(a_w_small[-1] - (1 - ETA * 0.01) ** STEPS) < 1e-12
# For b, whose gradient is large, the L2 term is divided by about 5: it shrinks b by about 0.02 in 100 steps, AdamW by about 0.1.
assert [round(p[-1], 3) for p in (b_l2, b_w, b_none)] == [0.998, 0.921, 1.018]
assert 0.015 < b_none[-1] - b_l2[-1] < 0.022 and 0.09 < b_none[-1] - b_w[-1] < 0.1

still(
    "Both weights start at 1. The loss gives a no gradient, and b a gradient of −5 and +5 in turn (made up). "
    "With L2 inside Adam, a ends at 0.224 whatever λ is, and b is hardly pulled from 1.018. AdamW takes the same share of both.",
    column(
        records(
            ["after 100 steps", "Adam + L2", "AdamW"],
            [
                ["a, λ = 0.1", "0.224", "0.905"],
                ["a, λ = 0.01", "0.224", "0.990"],
                ["b, λ = 0.1", "0.998", "0.921"],
                ["b, no decay", "1.018", "1.018"],
            ],
            focus="Adam + L2",
        ),
        title="The weight after 100 steps, η = 0.01",
    ),
)
