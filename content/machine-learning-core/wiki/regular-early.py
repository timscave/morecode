"""Early stopping: gradient descent fits the curve of degree 9 to the twelve recipes, step after step;
the error on the twelve kept aside turns, and training stops there."""

import random

from visuals import line, plot, point, step

rng = random.Random(66)
DEGREE = 9
AXES = ("steps of descent", 0, 300), ("mean squared error", 0, 0.35)
RATE = 0.1  # the learning rate η


def liked(minutes):
    """The assumed rule behind the made-up ratings: best around 38 minutes."""
    return 4.3 - 1.6 * ((minutes - 38) / 30) ** 2


def recipes(n):
    minutes = sorted(rng.sample(range(10, 66), n))
    return minutes, [round(liked(m) + rng.gauss(0, 0.25), 1) for m in minutes]


TRAIN = recipes(12)  # the twelve recipes the curve is fitted to
VALID = recipes(12)  # twelve others, kept aside to choose the penalty


def features(m):
    u = (m - 37.5) / 27.5  # minutes as a number from −1 to 1
    return [u**k for k in range(1, DEGREE + 1)]


def predict(wb, m):
    return wb[0] + sum(w * f for w, f in zip(wb[1:], features(m)))


def mse(wb, data):
    return sum((predict(wb, m) - y) ** 2 for m, y in zip(*data)) / len(data[0])


def descend(data, steps):
    """Gradient descent on the mean squared error, with no penalty, from a flat curve at the average:
    the weights after each step."""
    xs = [[1] + features(m) for m in data[0]]
    wb = [sum(data[1]) / len(xs)] + [0.0] * DEGREE
    found = [wb]
    for _ in range(steps):
        slope = [0.0] * len(wb)
        for x, y in zip(xs, data[1]):
            gap = sum(w * c for w, c in zip(wb, x)) - y
            slope = [s + 2 * gap * c / len(xs) for s, c in zip(slope, x)]
        wb = [w - RATE * s for w, s in zip(wb, slope)]
        found.append(wb)
    return found


path = descend(TRAIN, 300)
train = [mse(wb, TRAIN) for wb in path]
valid = [mse(wb, VALID) for wb in path]
stop = min(range(len(valid)), key=valid.__getitem__)
assert stop == 45 and (round(valid[stop], 3), round(train[stop], 3)) == (0.078, 0.059)
assert all(a > c for a, c in zip(train, train[1:]))  # the training error falls at every step
assert round(train[300], 3) == 0.027 and round(valid[150], 3) == round(valid[300], 3) == 0.115
CURVES = [line(list(enumerate(train)), name="training"), line(list(enumerate(valid)), name="validation", mark="now")]


def picture(at, mark="now"):
    return plot(*AXES, points=[point(at, valid[at], label=None if at == stop else f"{valid[at]:.3f}", mark=mark)], lines=CURVES)


step(
    f"Step 0: a flat curve at the average. Its error is {train[0]:.3f} on training and **{valid[0]:.3f}** on validation.",
    picture(0),
)
step(f"Step 20: both errors fall. Validation: **{valid[20]:.3f}**.", picture(20))
step(f"Step {stop}: the validation error is at its lowest, **{valid[stop]:.3f}**. From here on, the curve fits the noise.", picture(stop))
step(f"Step 150: training goes on falling, to {train[150]:.3f}, while validation has risen to **{valid[150]:.3f}**.", picture(150))
step(f"Training ends at step 300 ({train[300]:.3f}), but the weights kept are those of step {stop}, with **{valid[stop]:.3f}** on validation.", picture(stop, mark="done"))
