"""Plain steps, momentum, RMSProp and Adam, all run from the same start on the loss of `optim-valley`: the first step
by hand, then 100 steps with each one's rate picked from the same list by the same rule."""

import math

from visuals import column, records, still

TARGET, START = (1.0, 1.0), (-1.0, 3.0)


def loss(w):
    d1, d2 = w[0] - TARGET[0], w[1] - TARGET[1]
    return 0.5 * (d1 * d1 + 0.99 * d1 * d2 + 0.25 * d2 * d2)


def gradient(w, scale=1.0):
    d1, d2 = w[0] - TARGET[0], w[1] - TARGET[1]
    return (scale * (d1 + 0.495 * d2), scale * (0.495 * d1 + 0.25 * d2))


B_MOMENTUM, B_RMS, B1, B2, EPS = 0.9, 0.9, 0.9, 0.999, 1e-8


def run(kind, eta, steps, scale=1.0, corrected=True):
    """Plain: w ← w − η g. Momentum: u ← 0.9 u + g, w ← w − η u. RMSProp: v ← 0.9 v + 0.1 g², w ← w − η g / (√v + ε).
    Adam: the moving averages m and v of g and g², each divided by 1 − β to the t, and w ← w − η m̂ / (√v̂ + ε)."""
    w, v, m, u, path = list(START), [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [tuple(START)]
    for t in range(1, steps + 1):
        g = gradient(w, scale)
        for i in range(2):
            if kind == "plain":
                move = g[i]
            elif kind == "momentum":
                u[i] = B_MOMENTUM * u[i] + g[i]
                move = u[i]
            elif kind == "rmsprop":
                v[i] = B_RMS * v[i] + (1 - B_RMS) * g[i] ** 2
                move = g[i] / (math.sqrt(v[i]) + EPS)
            else:
                m[i] = B1 * m[i] + (1 - B1) * g[i]
                v[i] = B2 * v[i] + (1 - B2) * g[i] ** 2
                mh, vh = (m[i] / (1 - B1**t), v[i] / (1 - B2**t)) if corrected else (m[i], v[i])
                move = mh / (math.sqrt(vh) + EPS)
            w[i] -= eta * move
        path.append(tuple(w))
    return path


KINDS = [("plain", "plain"), ("momentum", "momentum"), ("rmsprop", "RMSProp"), ("adam", "Adam")]
GRID = [m * 10**e for e in (-3, -2, -1, 0) for m in (1, 2, 5)] + [10]  # 0.001, 0.002, 0.005, …, 5, 10
STEPS = 100

# The first step, η = 0.5, by hand. The gradient at the start is (−1.01, −0.49).
g0 = gradient(START)
assert [round(x, 2) for x in g0] == [-1.01, -0.49]
first = {}
for kind, _ in KINDS:
    p = run(kind, 0.5, 1)
    first[kind] = tuple(round(b - a, 3) for a, b in zip(p[0], p[1]))
assert first["plain"] == first["momentum"] == (0.505, 0.245)  # 0.5 × 1.01 and 0.5 × 0.49: momentum's first u is the gradient
assert first["rmsprop"] == (1.581, 1.581)  # 0.5 × g / √(0.1 g²) = 0.5 × 3.162: the same for both weights
assert first["adam"] == (0.5, 0.5)  # m̂ = g and v̂ = g², so m̂ / √v̂ is 1 whatever g is: η for both weights
# With PyTorch's default decay of 0.99 RMSProp's first step would be 10 η: 0.5 × g / √(0.01 g²) = 5 (with the decay 0.9 it is 3.16 η).
assert abs(0.5 * 1.01 / math.sqrt(0.01 * 1.01**2) - 5) < 1e-9
# Without the bias correction Adam's first step would be 3.16 η: m = 0.1 g and v = 0.001 g².
raw = run("adam", 0.5, 1, corrected=False)
assert [round(b - a, 3) for a, b in zip(raw[0], raw[1])] == [1.581, 1.581]

# Each one's rate: the lowest loss after 100 steps among those of GRID, from this one start.
tuned = {}
for kind, _ in KINDS:
    scored = []
    for eta in GRID:
        final = loss(run(kind, eta, STEPS)[-1])
        if final == final and final < 1e6:  # a rate that blows up is not a candidate
            scored.append((final, eta))
    tuned[kind] = min(scored)
assert {k: v[1] for k, v in tuned.items()} == {"plain": 1, "momentum": 2, "rmsprop": 0.05, "adam": 1}
assert [f"{tuned[k][0]:.1e}" for k, _ in KINDS] == ["6.4e-03", "4.2e-06", "3.4e-03", "5.5e-05"]

# Adam's step is in the units of the weight: no step of the run of η = 0.5 is longer than η, and a loss
# 100 times as large (all its gradients 100 times as large) gives the same path.
path = run("adam", 0.5, STEPS)
assert max(abs(b[i] - a[i]) for a, b in zip(path, path[1:]) for i in range(2)) <= 0.5
big = run("adam", 0.5, STEPS, scale=100.0)
assert max(abs(a[i] - b[i]) for a, b in zip(path, big) for i in range(2)) < 1e-6
# Plain steps are not: with the loss 100 times as large the first step is 100 times as long.
assert abs((run("plain", 0.01, 1, scale=100.0)[1][0] - START[0]) / (run("plain", 0.01, 1)[1][0] - START[0]) - 100) < 1e-9


still(
    "From the same start on the same loss. First table: the first step with η = 0.5 for all. Second: each one at its best η "
    "of 0.001, 0.002, 0.005, 0.01 … 10 after 100 steps, which says nothing yet about a network.",
    column(
        records(
            ["step", "w₁ moves", "w₂ moves"],
            [
                ["plain", "0.505", "0.245"],
                ["momentum", "0.505", "0.245"],
                ["RMSProp", "1.581", "1.581"],
                ["Adam", "0.500", "0.500"],
            ],
            now=3,
        ),
        title="The first step, η = 0.5",
    ),
    column(
        records(
            ["optimizer", "best η", "loss"],
            [
                ["plain", "1", "0.0064"],
                ["momentum", "2", "0.0000042"],
                ["RMSProp", "0.05", "0.0034"],
                ["Adam", "1", "0.000055"],
            ],
            focus="loss",
        ),
        title="After 100 steps, each at its best η",
    ),
)
