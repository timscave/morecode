"""The same descent with three learning rates: too small crawls, about right arrives, too large jumps across and climbs."""

from visuals import line, plot, point, step

AGES = [1, 2, 2, 3, 4, 5, 6, 7, 9, 11]  # years, x
PRICES = [570, 530, 475, 570, 515, 405, 430, 325, 215, 115]  # euros they sold for, y
N = len(AGES)
B = 640  # kept still, so that the loss is a curve of w alone


def loss(w):
    return sum((w * x + B - y) ** 2 for x, y in zip(AGES, PRICES)) / N


def slope(w):
    return 2 / N * sum((w * x + B - y) * x for x, y in zip(AGES, PRICES))


def descend(eta, steps):
    path = [0.0]
    for _ in range(steps):
        path.append(path[-1] - eta * slope(path[-1]))
    return path


def minus(n):
    return f"{n:,.1f}".replace("-", "−")


small, right, large = descend(0.001, 10), descend(0.01, 4), descend(0.03, 5)
assert [round(loss(w)) for w in (small[1], small[10])] == [62_594, 18_587]
assert [round(loss(w)) for w in (right[1], right[4])] == [8_537, 1_896]
# Too large: w lands on one side of −45 and then the other, each time further, and the loss rises.
losses = [loss(w) for w in large]
assert all(a < b for a, b in zip(losses, losses[1:])) and round(losses[5]) == 147_645
assert all((w + 45) * (v + 45) < 0 for w, v in zip(large, large[1:])) and all(abs(v + 45) > abs(w + 45) for w, v in zip(large, large[1:]))


# Any rate above 2 / (the curvature of the loss) diverges: the loss is steepest at 2 × the mean of age².
assert round(2 / (2 * sum(x * x for x in AGES) / N), 3) == 0.029


def picture(path, n):
    here = path[n]
    trail = [line([(w, loss(w) / 1000) for w in path[: n + 1]])] if n else []
    return plot(
        ("w, weight (€ a year)", -120, 30),
        ("loss, in thousands", 0, 160),
        points=[point(here, loss(here) / 1000, label=f"w = {minus(here)}", mark="now")],
        lines=[line(lambda x: loss(x) / 1000), *trail],
    )


step("Three learning rates η, from w = 0 where the loss is **71,955**. First η = 0.001, which is small.", picture(small, 0))
step("η = 0.001: after 10 steps w is only −23.0, and the loss is still **18,587**. It is going the right way, slowly.", picture(small, 10))
step("η = 0.01: the first step goes from 0 to −31.1, and the loss falls to **8,537**.", picture(right, 1))
step("After 4 steps w is −44.6 and the loss **1,896**, near the bottom, 1,890.", picture(right, 4))
step("η = 0.03: the first step goes past the bottom to −93.4, and the loss is **83,010**, more than at the start.", picture(large, 1))
step("After 5 steps w has jumped from side to side, each time further: −109.9 and a loss of **147,645**. It diverges.", picture(large, 5))
