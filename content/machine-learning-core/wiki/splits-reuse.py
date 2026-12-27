"""Fifty versions of a scam check, built to be no better than a coin, tried on one test set: the best one's score is not its own."""

import random
import statistics

from visuals import line, plot, point, step

VERSIONS, TEST, FRESH = 50, 100, 10_000
rng = random.Random(3)
labels = [True] * (TEST // 2) + [False] * (TEST // 2)  # a test of 100 listings, half of them scams, for the example


def accuracy(guesses, truth):
    return sum(g == t for g, t in zip(guesses, truth)) / len(truth)


def coin(n):
    return [rng.random() < 0.5 for _ in range(n)]


on_test = [accuracy(coin(TEST), labels) for _ in range(VERSIONS)]  # each version guesses at random
best = [max(on_test[:k]) for k in range(1, VERSIONS + 1)]
chosen = on_test.index(max(on_test)) + 1
fresh = accuracy(coin(FRESH), [rng.random() < 0.5 for _ in range(FRESH)])  # the chosen one, on 10,000 new listings
assert [round(best[k - 1] * 100) for k in (1, 10, 50)] == [51, 62, 66] and chosen == 38
assert round(fresh * 100) == 50

# This run is a lucky draw. Over 2,000 runs of the same thing, the best of 10 and of 50 average less.
typical = random.Random(5)
runs = [[sum(typical.random() < 0.5 for _ in range(TEST)) for _ in range(VERSIONS)] for _ in range(2000)]
typical_10 = statistics.mean(max(run[:10]) for run in runs)
typical_50 = statistics.mean(max(run) for run in runs)
assert (round(typical_10), round(typical_50)) == (58, 61)


def picture(k, new=False):
    points = [point(v + 1, a * 100, "tried") for v, a in enumerate(on_test[:k])]
    here = on_test.index(max(on_test[:k])) + 1
    points[here - 1]["mark"] = "now"
    if new:
        points.append(point(chosen, fresh * 100, "new", mark="now"))
    return plot(
        ("versions tried", 0, 50),
        ("accuracy (%)", 30, 80),
        points=points,
        lines=[line([(0, 50), (50, 50)], dashed=True)],
        groups=("tried", "new"),
    )


step(f"Fifty versions of the scam check, each guessing at random (dashed: 50%). A test of 100 listings scores the first: {best[0] * 100:.0f}%.", picture(1))
step(f"After 10 versions the best has {best[9] * 100:.0f}% on the test. Pick it, and report that.", picture(10))
step(f"After 50, version {chosen} has {best[49] * 100:.0f}%. Luck alone: a typical run gives {typical_50:.0f}%.", picture(50))
step(f"On 10,000 new listings the same version gets {fresh * 100:.0f}%, as a coin does. The test had been used up.", picture(50, new=True))
