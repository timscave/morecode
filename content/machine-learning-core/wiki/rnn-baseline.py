"""Four baselines and a small recurrent network on the 21 days after those it was trained on, in the mean
absolute error of tomorrow's highest reading. The series and the network are those of `rnn-forecast`;
the network is trained from 10 starts."""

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
fit = [(z[i - WINDOW : i], z[i]) for i in range(WINDOW, FIT)]
later = [(z[i - WINDOW : i], z[i]) for i in range(FIT, DAYS)]
H, EPOCHS, RATE, START = 3, 400, 0.5, 1  # chosen for run time, not for the later days' score


def forward(P, xs):
    h, states = [0.0] * H, [[0.0] * H]
    for x in xs:
        h = [math.tanh(P["x"][j] * x + sum(P["h"][j][k] * h[k] for k in range(H)) + P["b"][j]) for j in range(H)]
        states.append(h)
    return sum(v * t for v, t in zip(P["v"], h)) + P["c"], states


def train(seed):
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

nets = []
for seed in range(10):
    P = train(seed)
    nets.append(mean_error(lambda d: forward(P, z[d - 1 - WINDOW : d - 1])[0] * SD + MEAN))
assert [round(v, 3) for v in nets] == [0.26, 0.22, 0.219, 0.247, 0.208, 0.195, 0.251, 0.22, 0.283, 0.3]
median = sorted(nets)[4:6]
median = sum(median) / 2
assert round(median, 2) == 0.23 and 0.19 < min(nets) < 0.2 and round(max(nets), 2) == 0.3
shown = nets[START]
assert round(shown, 2) == 0.22


def bar(name, value, mark=None):
    return (name, value, f"{value:.2f}", None, mark)


still(
    "Mean error on the 21 later days: last week's number, 0.21 °C, beats yesterday's, 0.26. The network, 0.22, did not beat it.",
    column(
        bars(
            bar("the average", scores["average"]),
            bar("yesterday's", scores["yesterday"]),
            bar("last week's", scores["last week"], "now"),
            bar("last 4 weeks", scores["4 weeks"]),
            bar("the network", shown),
        ),
        title="Error of tomorrow's highest reading, in °C",
        note="days 120 to 140; the network: one of 10 starts, 0.2 to 0.3",
    ),
)
