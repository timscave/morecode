"""Four baselines and a small recurrent network on the 21 days after those it was trained on, in the mean
absolute error of tomorrow's highest reading. The series and the network are those of `rnn-forecast`;
the network is fitted from 40 starts, whose results are kept below, and one start is
run again here to check them."""

import math
import random

from visuals import bars, column, still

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



FIRST, LAST = FIT + 1, DAYS  # the later days, counted from 1


def mean_error(guess):
    return sum(abs(guess(d) - mx[d - 1]) for d in range(FIRST, LAST + 1)) / 21


average = sum(mx[:FIT]) / FIT
scores = {
    "average": mean_error(lambda d: average),
    "yesterday": mean_error(lambda d: mx[d - 2]),
    "last week": mean_error(lambda d: mx[d - 8]),
    "4 weeks": mean_error(lambda d: sum(mx[d - 1 - 7 * k] for k in range(1, 5)) / 4),
}
assert [round(v, 2) for v in scores.values()] == [0.27, 0.26, 0.21, 0.19]

# Yesterday's number misses most on Saturdays, the day after a Friday with its doors open: the three
# later Saturdays, days 125, 132 and 139.
saturdays = [d for d in range(FIRST, LAST + 1) if (d - 1) % 7 == 5]
assert saturdays == [125, 132, 139]
miss = {name: sum(abs(mx[d - back] - mx[d - 1]) for d in saturdays) / 3 for name, back in (("yesterday", 2), ("last week", 8))}
assert round(miss["yesterday"], 2) == 0.54 and round(miss["last week"], 2) == 0.03

# The error on days 120 to 140 of the network (H, EPOCHS, RATE above; fitted on days 1 to 119) from 40 starts,
# seeds 0 to 39, run once with this script's settings. Training all 40 takes about 40 seconds, so they are kept
# here, and the first start is run again to check them.
nets = [
    0.208, 0.204, 0.208, 0.238, 0.192, 0.204, 0.220, 0.208, 0.224, 0.195,
    0.203, 0.207, 0.244, 0.192, 0.231, 0.197, 0.198, 0.226, 0.214, 0.212,
    0.231, 0.251, 0.195, 0.208, 0.221, 0.258, 0.196, 0.214, 0.227, 0.213,
    0.188, 0.203, 0.209, 0.194, 0.231, 0.211, 0.229, 0.176, 0.185, 0.209,
]  # fmt: skip
assert len(nets) == 40
P = train(START)
shown = mean_error(lambda d: forward(P, z[d - 1 - WINDOW : d - 1])[0] * SD + MEAN)
assert round(shown, 3) == nets[START]
ordered = sorted(nets)
median = (ordered[19] + ordered[20]) / 2
assert round(median, 2) == 0.21 and round(min(nets), 2) == 0.18 and round(max(nets), 2) == 0.26


def bar(name, value, mark=None):
    return (name, round(value, 3), f"{value:.2f}", None, mark)


still(
    "Mean error, on these 21 days: last week's 0.21 °C beats yesterday's 0.26. The network's median over 40 starts, 0.21, "
    "does not beat last week's, and the last 4 weeks' 0.19 does better still.",
    column(
        bars(
            bar("the average", scores["average"]),
            bar("yesterday's", scores["yesterday"]),
            bar("last week's", scores["last week"], "now"),
            bar("last 4 weeks", scores["4 weeks"]),
            bar("the network", median),
        ),
        title="Error of tomorrow's highest reading, in °C",
        note="days 120 to 140; the network: median of 40 starts, 0.18 to 0.26",
    ),
)
