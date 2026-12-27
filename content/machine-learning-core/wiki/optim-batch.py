"""Batch size: steps in an epoch of 48,000 apples, the numbers kept for a training step, and how much one weight's
gradient varies from batch to batch (measured: 1,000 random batches of each size)."""

import math
import random
import statistics

from visuals import bars, column, records, still

APPLES, PER_APPLE = 48_000, 43  # the grading network keeps 43 numbers for each apple (8 measures) of a batch (`backprop-memory`)
SIZES = [16, 64, 256, 1024]
steps = [math.ceil(APPLES / b) for b in SIZES]
kept = [PER_APPLE * b for b in SIZES]
assert steps == [3_000, 750, 188, 47] and kept == [688, 2_752, 11_008, 44_032]

# 48,000 apples (assumed: half kept well, half went bad, as in `net-rings`), and a network with 8 ReLU neurons from its start 0.
rng = random.Random(5)
apples = []
for i in range(APPLES):
    far = rng.uniform(0.0, 0.95) if i % 2 == 0 else rng.uniform(1.45, 2.3)
    angle = rng.uniform(0, 2 * math.pi)
    apples.append((far * math.cos(angle), far * math.sin(angle), i % 2 == 0))
net = random.Random(0)
W = [[net.gauss(0, 1), net.gauss(0, 1)] for _ in range(8)]
V = [net.gauss(0, 1) for _ in range(8)]


def sigmoid(z):
    return 0.0 if z < -50 else 1 / (1 + math.exp(-z))


# For the output bias the gradient of one apple is ŷ − y; a batch's gradient is the mean of these.
errors = []
for x1, x2, kept_well in apples:
    h = [max(w1 * x1 + w2 * x2, 0) for w1, w2 in W]
    errors.append(sigmoid(sum(v * t for v, t in zip(V, h))) - kept_well)
sd = statistics.pstdev(errors)
assert round(sd, 2) == 0.62

draw = random.Random(1)
spread = {b: statistics.pstdev(statistics.fmean(draw.sample(errors, b)) for _ in range(1_000)) for b in SIZES}
# A batch of 4 times as many apples varies about half as much: the spread is about sd / √batch.
for b in SIZES:
    assert abs(spread[b] / (sd / math.sqrt(b)) - 1) < 0.08
assert all(1.8 < spread[a] / spread[b] < 2.2 for a, b in zip(SIZES, SIZES[1:]))
assert [round(spread[b], 3) for b in SIZES] == [0.148, 0.078, 0.037, 0.019]

still(
    "A bigger batch gives a steadier gradient: 4 times the apples, about half the spread. It takes fewer steps over the 48,000 apples "
    "and keeps more numbers in memory.",
    column(
        records(
            ["batch", "steps", "kept"],
            [[f"{b:,}", f"{s:,}", f"{k:,}"] for b, s, k in zip(SIZES, steps, kept)],
            focus="steps",
        ),
        title="One epoch, 48,000 apples",
        note="kept: numbers kept in a training step, 43 an apple",
    ),
    column(
        bars(*[(f"batch {b:,}", round(spread[b], 3), f"{spread[b]:.3f}") for b in SIZES]),
        title="How much one gradient varies",
        note="the output bias's gradient, 1,000 batches of each size",
    ),
)
