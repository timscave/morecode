"""A ball on the loss curve of w, with b kept at 640: each step is η times the slope, so steps shrink near the bottom."""

from visuals import line, plot, point, step

AGES = [1, 2, 2, 3, 4, 5, 6, 7, 9, 11]  # years, x
PRICES = [570, 530, 475, 570, 515, 405, 430, 325, 215, 115]  # euros they sold for, y
N = len(AGES)
B = 640  # kept still, so that the loss is a curve of w alone
ETA = 0.01


def loss(w):
    """The mean squared error of the line ŷ = w·x + 640 on the ten bikes."""
    return sum((w * x + B - y) ** 2 for x, y in zip(AGES, PRICES)) / N


def slope(w):
    """How fast the loss rises as w rises."""
    return 2 / N * sum((w * x + B - y) * x for x, y in zip(AGES, PRICES))


def minus(n):
    return f"{n:,.1f}".replace("-", "−")


w, path = 0.0, [0.0]
for _ in range(5):
    w -= ETA * slope(w)
    path.append(w)
assert [round(w, 1) for w in path] == [0, -31.1, -40.7, -43.7, -44.6, -44.9]
assert round(slope(0)) == 3_114 and round(loss(0)) == 71_955 and round(loss(-45)) == 1_890 and abs(slope(-45)) < 1e-9
steps = [abs(path[i + 1] - path[i]) for i in range(5)]
assert all(a > b for a, b in zip(steps, steps[1:]))  # every step is shorter than the one before


def picture(n, mark="now"):
    seen = [point(p, loss(p) / 1000) for p in path[:n]] + [point(path[n], loss(path[n]) / 1000, label=f"w = {minus(path[n])}", mark=mark)]
    seen += [point(path[n], loss(path[n]) / 1000)] * (5 - n)  # not reached yet: still under the ball, so that the points keep their order
    return plot(("w, weight (€ a year)", -60, 10), ("loss, in thousands", 0, 80), points=seen, lines=[line(lambda x: loss(x) / 1000)])


step(
    "Start at w = 0, with b kept at 640. The loss is **71,955**, and the curve is rising there: its slope is +3,114.",
    picture(0),
)
for n in range(1, 6):
    last = n == 5
    say = (
        f"Step {n}: the slope was {slope(path[n - 1]):,.0f}, so w falls by {ETA} × {slope(path[n - 1]):,.0f} = {minus(steps[n - 1])}. The loss is **{loss(path[n]):,.0f}**."
    )
    if last:
        say = f"Step 5: a slope of {slope(path[4]):,.1f} lowers w by {minus(steps[4])}. It is close to −45, where the slope is 0 and the loss **{loss(path[5]):,.0f}**."
    step(say, picture(n, mark="done" if last else "now"))
