"""Does dropout help? A network of 32 ReLU neurons trained on 30 apples whose labels are noisy, with no dropout and with
p = 0.2 and 0.5 on its hidden layer: the error on 300 validation apples picks p, and the 3,000 test apples are used once, for
the one chosen and for none. 20 starts, kept below as numbers with one short run to check them."""

import math
import random
import statistics

from visuals import column, records, still


def apple(rng):
    """An apple at a distance from the target, in a random direction (made up): it kept well with chance 0.9 within 1.2 units
    of the target and 0.1 beyond, so that even a perfect rule is wrong on 1 in 10."""
    far, angle = rng.uniform(0, 2.3), rng.uniform(0, 2 * math.pi)
    return far * math.cos(angle), far * math.sin(angle), int(rng.random() < (0.9 if far < 1.2 else 0.1))


def sigmoid(z):
    return 1 / (1 + math.exp(-z)) if z > -50 else 0.0


H = 32


def train(seed, p, steps=1500, rate=0.3):
    """Gradient descent on the log loss of all 30 apples, with dropout p on the hidden layer in each step (0 for none).
    Returns the share of wrong answers on the 30, on 300 validation apples and on 3,000 test apples."""
    rng = random.Random(1000 + seed)
    data = [apple(rng) for _ in range(30)]
    r = random.Random(seed)
    W = [[r.gauss(0, 0.7), r.gauss(0, 0.7)] for _ in range(H)]
    B, V, c, n = [0.0] * H, [r.gauss(0, 1 / math.sqrt(H)) for _ in range(H)], 0.0, len(data)
    drop = random.Random(77 + seed)
    for _ in range(steps):
        gW, gB, gV, gc = [[0, 0] for _ in range(H)], [0] * H, [0] * H, 0
        keep = [0 if drop.random() < p else 1 / (1 - p) for _ in range(H)] if p > 0 else [1] * H
        for x1, x2, y in data:
            a = [W[j][0] * x1 + W[j][1] * x2 + B[j] for j in range(H)]
            h = [max(t, 0) * keep[j] for j, t in enumerate(a)]
            e = sigmoid(sum(V[j] * h[j] for j in range(H)) + c) - y
            gc += e
            for j in range(H):
                gV[j] += e * h[j]
                d = e * V[j] * keep[j] * (a[j] > 0)
                gW[j][0], gW[j][1], gB[j] = gW[j][0] + d * x1, gW[j][1] + d * x2, gB[j] + d
        for j in range(H):
            W[j][0] -= rate * gW[j][0] / n
            W[j][1] -= rate * gW[j][1] / n
            B[j] -= rate * gB[j] / n
            V[j] -= rate * gV[j] / n
        c -= rate * gc / n

    def wrong(apples):  # no dropout when predicting
        total = 0
        for x1, x2, y in apples:
            h = [max(W[j][0] * x1 + W[j][1] * x2 + B[j], 0) for j in range(H)]
            total += (sigmoid(sum(V[j] * h[j] for j in range(H)) + c) > 0.5) != y
        return total / len(apples)


    def draw(seed_, m):
        rr = random.Random(seed_)
        return [apple(rr) for _ in range(m)]

    return wrong(data), wrong(draw(5000 + seed, 300)), wrong(draw(9000 + seed, 3000))


# Starts 0 to 19, 1,500 steps, run once with these settings (about 30 seconds in all), the share wrong on the 300
# validation apples and, for no dropout and the p chosen on validation, the 3,000 test apples. Start 0 with no dropout is run again for 200 steps to check the code.
VALID = {
    0.0: [0.22, 0.18, 0.2567, 0.2233, 0.2033, 0.1533, 0.1733, 0.21, 0.1167, 0.2033, 0.36, 0.2833, 0.2833, 0.2067, 0.2367, 0.3167, 0.19, 0.2733, 0.36, 0.1667],
    0.2: [0.1733, 0.17, 0.2267, 0.2067, 0.2133, 0.1633, 0.2033, 0.1967, 0.1467, 0.2, 0.3333, 0.21, 0.3033, 0.1967, 0.23, 0.2933, 0.15, 0.29, 0.31, 0.1667],
    0.5: [0.1633, 0.1833, 0.2267, 0.2167, 0.2167, 0.18, 0.2033, 0.18, 0.16, 0.2133, 0.3, 0.2, 0.2533, 0.21, 0.2333, 0.2767, 0.1533, 0.2933, 0.3267, 0.1633],
}  # fmt: skip
TEST = {  # p = 0.5 is not here: it was not chosen on validation, so the test apples are not used for it
    0.0: [0.235, 0.152, 0.2653, 0.203, 0.212, 0.173, 0.166, 0.238, 0.1783, 0.209, 0.3577, 0.2807, 0.3143, 0.2437, 0.1813, 0.3593, 0.173, 0.3007, 0.3067, 0.1667],
    0.2: [0.1927, 0.156, 0.2363, 0.187, 0.23, 0.1607, 0.194, 0.215, 0.1933, 0.2047, 0.3117, 0.226, 0.336, 0.2357, 0.177, 0.3137, 0.1423, 0.2873, 0.2663, 0.154],
}  # fmt: skip
assert tuple(round(v, 4) for v in train(0, 0.0, steps=200)) == (0.0333, 0.18, 0.2073)

middle = {p: statistics.median(v) for p, v in VALID.items()}
chosen = min(middle, key=middle.get)  # picked on the validation apples
assert chosen == 0.2 and [round(middle[p], 3) for p in VALID] == [0.215, 0.205, 0.212]
test = {p: statistics.median(v) for p, v in TEST.items()}  # only 0 and the chosen one are reported
assert [round(test[p], 3) for p in (0.0, chosen)] == [0.223, 0.21]
better = sum(a < b for a, b in zip(TEST[chosen], TEST[0.0]))
assert better == 15 and all(len(v) == 20 for v in (*VALID.values(), *TEST.values()))
gains = [round(100 * (a - b), 1) for a, b in zip(TEST[0.0], TEST[chosen])]  # points, positive where dropout is better
assert (min(gains), max(gains), sum(g < 0 for g in gains)) == (-2.8, 5.5, 5)


def percent(v):
    return f"{100 * v:.1f}%"


still(
    "Wrong answers of one network, median of 20 starts. p was picked on 300 validation apples, and the 3,000 test apples "
    "were used once: 22.3% without dropout, 21.0% with p = 0.2, lower in 15 of the 20 starts and higher in 5.",
    column(
        records(
            ["dropout p", "validation", "test"],
            [
                ["none", percent(middle[0.0]), percent(test[0.0])],
                ["0.2", percent(middle[0.2]), percent(test[0.2])],
                ["0.5", percent(middle[0.5]), "not used"],
            ],
            now=1,
        ),
        title="Share wrong, 30 apples to train on",
        note="even a perfect rule is wrong on 10%",
    ),
)
