"""Training a body from scratch on 200 photos against starting from pretrained weights. The curves
are ASSUMED numbers, drawn from simple formulas, to show the usual shapes: they are not a measurement."""

import math

from visuals import column, line, plot, still

EPOCHS = 30
AXES = ("epoch", 0, EPOCHS), ("error % (assumed)", 0, 60)


def curve(start, end, speed, bump=0.0, bump_at=0):
    """An error that falls from `start` toward `end`; `bump` adds the rise after `bump_at` epochs."""
    def f(x):
        y = end + (start - end) * math.exp(-speed * x)
        if bump and x > bump_at:
            y += bump * (1 - math.exp(-0.15 * (x - bump_at)))
        return y
    return f


# From scratch: the training error goes to 0, the validation error stops near 38 and creeps up.
scratch_train = curve(60, 0, 0.18)
scratch_valid = curve(60, 36, 0.3, bump=4, bump_at=10)
# Pretrained: both start low and fall; the gap is small.
tuned_train = curve(30, 6, 0.25)
tuned_valid = curve(34, 13, 0.3)
assert scratch_train(30) < 1 and scratch_valid(30) > scratch_valid(10) > 36
assert tuned_valid(30) < scratch_valid(30) and tuned_train(30) > scratch_train(30)


def points(f):
    return [(x, f(x)) for x in range(0, EPOCHS + 1)]


still(
    "Assumed numbers, not a measurement: from scratch the error on training photos goes to 0 while the validation error stays high.",
    column(
        plot(*AXES, lines=[line(points(scratch_train), "training"), line(points(scratch_valid), "validation", mark="now")]),
        title="from scratch",
        note="assumed: 200 training, 50 validation photos",
    ),
    column(
        plot(*AXES, lines=[line(points(tuned_train), "training"), line(points(tuned_valid), "validation", mark="now")]),
        title="from pretrained weights",
        note="assumed: the same photos",
    ),
)
