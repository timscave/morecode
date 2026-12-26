"""One descent on the ten bikes' ages as they are, one on the ages standardised: the same loss, two real runs."""

import math

from visuals import level, line, plot, point, step

AGES = [1, 2, 2, 3, 4, 5, 6, 7, 9, 11]  # years, x
PRICES = [570, 530, 475, 570, 515, 405, 430, 325, 215, 115]  # euros they sold for, y
N = len(AGES)
MEAN = sum(AGES) / N
SPREAD = math.sqrt(sum((x - MEAN) ** 2 for x in AGES) / N)
assert MEAN == 5 and round(SPREAD, 2) == 3.10
STANDARD = [(x - MEAN) / SPREAD for x in AGES]


def cost(w, b):
    """The mean squared error of ŷ = w·age + b, whatever the numbers the run itself uses."""
    return sum((w * x + b - y) ** 2 for x, y in zip(AGES, PRICES)) / N


def descend(xs, eta, steps):
    """Gradient descent on w and b from (0, 0), in the numbers of `xs`."""
    w = b = 0.0
    path = [(w, b)]
    for _ in range(steps):
        gw = 2 / N * sum((w * x + b - y) * x for x, y in zip(xs, PRICES))
        gb = 2 / N * sum((w * x + b - y) for x, y in zip(xs, PRICES))
        w, b = w - eta * gw, b - eta * gb
        path.append((w, b))
    return path


assert round(cost(0, 0)) == 193_555
# The largest rate a run can take is 2 / (its largest curvature): 0.028 for the plain ages, 1 for the standardised.
largest = 2 / (((2 * sum(x * x for x in AGES) / N + 2) + math.sqrt((2 * sum(x * x for x in AGES) / N - 2) ** 2 + 4 * (2 * MEAN) ** 2)) / 2)
assert round(largest, 3) == 0.028
RAW_ETA, STANDARD_ETA = 0.025, 0.4  # each close to the largest rate it can take: 0.028 and 1
raw = descend(AGES, RAW_ETA, 100)
standard = descend(STANDARD, STANDARD_ETA, 100)
# Drawn in the weights of the plain age: ŷ = w'·(age − 5)/3.10 + b' is (w'/3.10)·age + (b' − 5·w'/3.10).
drawn = [(w / SPREAD, b - MEAN * w / SPREAD) for w, b in standard]
assert round(drawn[-1][0], 6) == -45 and round(drawn[-1][1], 6) == 640 and round(cost(*drawn[-1])) == 1_890
assert all(abs(cost(*d) - sum((w * x + b - y) ** 2 for x, y in zip(STANDARD, PRICES)) / N) < 1e-6 for d, (w, b) in zip(drawn, standard))
# The plain run crosses the narrow valley at every step, and is far from the bottom after 100 steps.
assert [round(cost(*raw[n])) for n in (1, 3, 10, 100)] == [157_367, 120_660, 86_893, 9_101]
assert [round(cost(*drawn[n])) for n in (1, 3, 10)] == [9_557, 1_902, 1_890]
jumps = [raw[n + 1][0] - raw[n][0] for n in range(12)]
assert all(a * b < 0 for a, b in zip(jumps, jumps[1:]))  # w goes up, down, up, down: it crosses the valley each step
assert all(abs(w - raw[12][0]) < 40 for w, _ in raw[3:12]) and raw[1][0] > 80


def picture(n):
    rings = [level(cost, 1_890 + extra, (-45, 640)) for extra in (150, 600, 2_400)]
    trails = [line(raw[: n + 1], mark="now"), line(drawn[: n + 1])] if n else []
    return plot(
        ("w, weight (€ a year)", -60, 100),
        ("b, the bias (€)", 0, 800),
        points=[point(raw[n][0], raw[n][1], "plain age"), point(drawn[n][0], drawn[n][1], "standardised age")],
        lines=[*rings, *trails],
        groups=("plain age", "standardised age"),
    )


step("Both start at w = 0, b = 0, loss **193,555**. Grey rings join equal loss: a long, narrow valley.", picture(0))
step(
    f"After 1 step the plain run is at w = {raw[1][0]:.1f}, across the valley; the standardised run is at {drawn[1][0]:.1f}.".replace("-", "−"),
    picture(1),
)
step(
    f"Its w goes {raw[1][0]:.1f}, {raw[2][0]:.1f}, {raw[3][0]:.1f}, back and forth: loss {cost(*raw[3]):,.0f}. The standardised run is at {cost(*drawn[3]):,.0f}.",
    picture(3),
)
step(
    f"After 10 steps the standardised run is at the bottom, loss **{cost(*drawn[10]):,.0f}**. The plain run is at **{cost(*raw[10]):,.0f}**.",
    picture(10),
)
step(
    f"After 100 steps the plain run is along the valley, but still at **{cost(*raw[100]):,.0f}**, not 1,890.",
    picture(100),
)
