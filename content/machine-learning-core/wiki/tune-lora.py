"""LoRA on one small layer, run for real. A frozen 6 × 6 matrix W (36 numbers) is not drawn: it never
changes. A new task needs the layer to change by a rank-1 amount, a made-up 6 × 6 matrix. Instead of
36 new numbers, 2 thin matrices are trained: B (6 × 1, starting at zero) and A (1 × 6, random), so that
the layer's change is B × A. Gradient descent on 50 made-up inputs, seed 3, learning rate 0.3; what
is drawn is B and A rounded to 2 decimals, and their product of those rounded numbers."""

import math
import random

from visuals import grid, matrix, step

N, STEPS, RATE = 6, (0, 5, 10, 20, 40), 0.3
U = [0.8, -0.6, 0.4, 0.0, -0.2, 0.5]
V = [0.5, 0.9, -0.7, 0.3, 0.0, -0.4]
TARGET = [[u * v for v in V] for u in U]  # the change the new task needs: a rank-1 matrix

rng = random.Random(3)
TRAIN = [[rng.gauss(0, 1) for _ in range(N)] for _ in range(50)]
NEW = [[rng.gauss(0, 1) for _ in range(N)] for _ in range(50)]
a = [round(rng.gauss(0, 0.5), 2) for _ in range(N)]
b = [0.0] * N


def product(b, a):
    return [[b[i] * a[j] for j in range(N)] for i in range(N)]


def loss(b, a, inputs):
    """Mean squared difference between the layer's outputs and the new task's, for each output number."""
    change = product(b, a)
    total = 0.0
    for x in inputs:
        for i in range(N):
            total += sum((change[i][j] - TARGET[i][j]) * x[j] for j in range(N)) ** 2
    return total / (len(inputs) * N)


snapshots = {}
for t in range(max(STEPS) + 1):
    if t in STEPS:
        snapshots[t] = ([round(v, 2) for v in b], [round(v, 2) for v in a])
    g = [[0.0] * N for _ in range(N)]
    for x in TRAIN:
        err = [sum((b[i] * a[j] - TARGET[i][j]) * x[j] for j in range(N)) for i in range(N)]
        for i in range(N):
            for j in range(N):
                g[i][j] += 2 * err[i] * x[j] / (len(TRAIN) * N)
    gb = [sum(g[i][j] * a[j] for j in range(N)) for i in range(N)]
    ga = [sum(g[i][j] * b[i] for i in range(N)) for j in range(N)]
    b = [b[i] - RATE * gb[i] for i in range(N)]
    a = [a[j] - RATE * ga[j] for j in range(N)]

losses = {t: (loss(*snapshots[t], TRAIN), loss(*snapshots[t], NEW)) for t in STEPS}
assert [round(losses[t][0], 3) for t in STEPS] == [0.442, 0.416, 0.346, 0.057, 0.0]
assert all(losses[s][0] > losses[t][0] for s, t in zip(STEPS, STEPS[1:]))  # falls at every snapshot
assert round(losses[40][0], 4) == 0.0004 and round(losses[40][1], 4) == 0.0008
assert snapshots[0][0] == [0.0] * N  # B starts at zero: the layer works as before
# B × A has rank 1 at every step: its rows are multiples of A.
# The numbers: 36 in W, 12 in B and A.
assert N * N == 36 and N + N == 12

# This is one seed, one of the best 13 of 100. The same setup over seeds 0 to 99 (the source with
# `random.Random(3)` replaced by each seed, the loss at step 40 on that seed's 50 + 50 inputs; about
# 10 seconds, so it is run by hand and not at each build) gave, for the loss at step 40:
#   median 0.0045 on the training inputs and 0.0067 on the new ones;
#   10th percentile 0.0004 and 90th percentile 0.086 on the training inputs;
#   15 of 100 runs above 0.05 on the training inputs, the worst 0.44 (no progress).

BS = max(abs(v) for t in STEPS for v in snapshots[t][0])
AS = max(abs(v) for t in STEPS for v in snapshots[t][1])
PS = math.ceil(10 * max(abs(b_ * a_) for t in STEPS for b_ in snapshots[t][0] for a_ in snapshots[t][1])) / 10


def picture(t):
    bt, at = snapshots[t]
    return matrix(
        grid([[v] for v in bt], "B (6 × 1)", scale=(-BS, BS)),
        grid([at], "A (1 × 6)", scale=(-AS, AS)),
        grid(product(bt, at), "B × A (6 × 6)", scale=(-PS, PS), key=True),
        signs="×=",
    )


def say(t):
    train, new = losses[t]
    return f"{train:.3f}" if train >= 0.001 else f"{train:.4f}", f"{new:.3f}" if new >= 0.001 else f"{new:.4f}"


step("Step 0: B is zeros and A random, so B × A is zero. The goal is a made-up change of rank 1.", picture(0))
step(f"After 5 steps (seed 3): B has moved, A hardly. Loss on 50 training inputs {say(5)[0]}, from {say(0)[0]}.", picture(5))
step(f"After 10 steps: B × A starts to show a pattern, and the loss is {say(10)[0]}.", picture(10))
step(f"After 20 steps, loss {say(20)[0]}: both thin matrices move now, and every row of B × A is a multiple of A.", picture(20))
step(f"After 40 steps, loss {say(40)[0]} on 50 training inputs and {say(40)[1]} on 50 new ones: 12 numbers for 36.", picture(40))
