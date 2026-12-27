"""Dropout on a layer of 6 neurons for apple 118: in each training step some are off and the rest are scaled by 1 / (1 − p);
when predicting all are on. The numbers are made up; the next neuron adds the six, each times 0.5."""

import random

from visuals import row, step

P = 0.5
H = [2, 1, 3, 1, 2, 3]  # the layer's outputs for apple 118
W = 0.5  # the next neuron's weight for each of them
NAMES = ["h₁", "h₂", "h₃", "h₄", "h₅", "h₆"]
SCALE = 1 / (1 - P)  # 2


def drop(rng):
    """Each neuron is off with probability P, independently; the others are multiplied by 1 / (1 − P)."""
    return [0.0 if rng.random() < P else h * SCALE for h in H]


def total(values):
    return W * sum(values)


rng = random.Random(0)
masks = [drop(rng) for _ in range(10_000)]
first, second = masks[0], masks[1]
assert total(H) == 6.0
# On average over many masks the next neuron gets what it gets with none off: that is why the rest are scaled.
average = sum(total(m) for m in masks) / len(masks)
assert abs(average - 6.0) < 0.1
assert first != second and total(first) != total(second)


def picture(values, mark_kept=True):
    """A neuron whose number is 0 here is off: every number of H is above 0."""
    kept = [i for i, v in enumerate(values) if v != 0]
    return row(["off" if v == 0 else f"{v:g}" for v in values], "what the layer passes on", "neuron", names=NAMES, now=kept if mark_kept else None)


step("A layer of 6 neurons passes on 2, 1, 3, 1, 2, 3 for apple 118. The next neuron adds them, each times 0.5: **6**.", picture(H, mark_kept=False))
step(f"Training, p = 0.5: each neuron is off with chance 0.5. Those left are times 2. The next neuron gets **{total(first):g}**.", picture(first))
step(f"The next step of training: other neurons are off, and it gets **{total(second):g}**. A neuron cannot count on its neighbours.", picture(second))
step(f"The mean over 10,000 such steps is **{average:.2f}**, as with none off: times 2 keeps the average.", picture(H, mark_kept=False))
step("Predicting: all six are on and nothing is scaled. The next neuron gets **6**.", picture(H, mark_kept=False))
