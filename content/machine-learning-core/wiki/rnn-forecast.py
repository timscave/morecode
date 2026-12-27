"""A week of cold room 3's highest readings in, tomorrow's out. The series is made here: readings every
10 minutes for 140 days, a door that opens on weekdays between 6 and 18 o'clock, a compressor that
swings the temperature, and the highest reading of each day. A small recurrent network (4 units) is
chosen on days 99 to 119, fitted on days 1 to 119 and reads the week before each of three later days."""

import math
import random

from visuals import line, plot, point, step

DAYS, FIT = 140, 119  # days 1 to 119 are fitted, 120 to 140 come later; day 1 is a Monday
WINDOW = 7


def readings():
    rng = random.Random(5)
    highest = []
    for d in range(DAYS):
        weekday = d % 7 < 5
        door, day = 0.0, []
        for k in range(144):  # a reading every 10 minutes
            saw = 0.30 * (((k % 5) / 4) * 2 - 1)  # the compressor: 50 minutes up and down
            if weekday and 6 <= k / 6 < 18 and rng.random() < 0.06:
                door += rng.uniform(0.5, 1.2)
            door *= 0.6
            day.append(1.0 + saw + door + rng.gauss(0, 0.03))
        highest.append(round(max(day), 2))
    return highest


mx = readings()
assert len(mx) == 140 and 1.2 < min(mx) and max(mx) < 3.0
MEAN, SD = 1.6, 0.4  # to give the network numbers near −1 to 1
z = [(v - MEAN) / SD for v in mx]
windows = lambda lo, hi: [(z[i - WINDOW : i], z[i]) for i in range(lo, hi)]  # targets: days lo + 1 to hi
early, fit = windows(WINDOW, 98), windows(WINDOW, FIT)  # targets days 8 to 98; days 8 to 119
# No later day chose anything. The size (H units) and the number of steps were chosen on days 99 to 119,
# from networks fitted on the windows before them (targets days 8 to 98): 5 starts for each of 3 sizes and
# 3 step counts, the lowest median error on days 99 to 119 wins. The chosen network is then fitted again on
# days 1 to 119 and scored once, on days 120 to 140. Median error (°C) on days 99 to 119 for H 2/3/4 units,
# with 100/200/400 steps:
CHOSEN_ON_DAYS_99_TO_119 = {
    (2, 100): 0.192, (2, 200): 0.183, (2, 400): 0.191,
    (3, 100): 0.178, (3, 200): 0.165, (3, 400): 0.190,
    (4, 100): 0.158, (4, 200): 0.171, (4, 400): 0.179,
}
H, EPOCHS = min(CHOSEN_ON_DAYS_99_TO_119, key=CHOSEN_ON_DAYS_99_TO_119.get)
assert (H, EPOCHS) == (4, 100)
RATE, START = 0.5, 0  # the learning rate was not tuned; START is the first start, not the best one


def forward(P, xs):
    h, states = [0.0] * H, [[0.0] * H]
    for x in xs:
        h = [math.tanh(P["x"][j] * x + sum(P["h"][j][k] * h[k] for k in range(H)) + P["b"][j]) for j in range(H)]
        states.append(h)
    return sum(v * t for v, t in zip(P["v"], h)) + P["c"], states


def train(seed, fit=fit):
    r = random.Random(seed)
    P = {
        "x": [r.gauss(0, 0.5) for _ in range(H)],
        "h": [[r.gauss(0, 0.5 / H**0.5) for _ in range(H)] for _ in range(H)],
        "b": [0.0] * H,
        "v": [r.gauss(0, 0.5) for _ in range(H)],
        "c": 0.0,
    }
    for _ in range(EPOCHS):
        G = {"x": [0.0] * H, "h": [[0.0] * H for _ in range(H)], "b": [0.0] * H, "v": [0.0] * H, "c": 0.0}
        for xs, y in fit:
            out, hs = forward(P, xs)
            d = 2 * (out - y)
            G["c"] += d
            for j in range(H):
                G["v"][j] += d * hs[-1][j]
            dh = [d * P["v"][j] for j in range(H)]
            for t in range(len(xs), 0, -1):  # back through the steps: the same weights add up
                da = [dh[j] * (1 - hs[t][j] ** 2) for j in range(H)]
                for j in range(H):
                    G["x"][j] += da[j] * xs[t - 1]
                    G["b"][j] += da[j]
                    for k in range(H):
                        G["h"][j][k] += da[j] * hs[t - 1][k]
                dh = [sum(da[j] * P["h"][j][k] for j in range(H)) for k in range(H)]
        n = len(fit)
        for j in range(H):
            P["x"][j] -= RATE * G["x"][j] / n
            P["b"][j] -= RATE * G["b"][j] / n
            P["v"][j] -= RATE * G["v"][j] / n
            for k in range(H):
                P["h"][j][k] -= RATE * G["h"][j][k] / n
        P["c"] -= RATE * G["c"] / n
    return P


def error(P, days):
    return sum(abs(forward(P, z[d - 1 - WINDOW : d - 1])[0] * SD + MEAN - mx[d - 1]) for d in days) / len(days)


# One start, from the networks fitted before day 99, on days 99 to 119 (the 5-start median is above):
assert round(error(train(START, early), range(99, FIT + 1)), 3) == 0.152

P = train(START)  # fitted on days 1 to 119; days 120 to 140 are scored once


def predict(day):
    """Tomorrow's highest reading, in °C, from the 7 days before day `day` (1 is the first day)."""
    return forward(P, z[day - 1 - WINDOW : day - 1])[0] * SD + MEAN


MAE = error(P, range(FIT + 1, DAYS + 1))
assert round(MAE, 3) == 0.208

GROUPS = ("fitted on", "later days", "forecast")
SHOWN = range(106, 141)
AXES = ("day", 105, 141), ("highest reading (°C)", 1, 3)


def picture(day):
    window = range(day - WINDOW, day)
    pts = [
        point(d, mx[d - 1], GROUPS[d > FIT], mark="now" if d in window else "open" if d == day else None)
        for d in SHOWN
    ]
    pts.append(point(day, round(predict(day), 2), GROUPS[2]))
    return plot(*AXES, groups=GROUPS, points=pts)


def sentence(day, name):
    return (
        f"{name}, day {day}: reads days {day - WINDOW}–{day - 1}, says {predict(day):.2f} °C. "
        f"Was {mx[day - 1]:.2f}; yesterday's was {mx[day - 2]:.2f}."
    )


for day, name in ((120, "Monday"), (123, "Thursday"), (125, "Saturday")):
    assert (day - 1) % 7 == {"Monday": 0, "Thursday": 3, "Saturday": 5}[name]
    step(sentence(day, name), picture(day))
