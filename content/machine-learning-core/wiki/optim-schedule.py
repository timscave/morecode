"""A learning-rate schedule drawn from its formula: warm-up for 500 steps up to η = 0.001, then a cosine down to 0
at step 15,000, which is 20 epochs of 750 steps (48,000 photos, 64 a step)."""

import math

from visuals import line, plot, point, step

PHOTOS, BATCH, EPOCHS = 48_000, 64, 20  # assumed: 48,000 of the 60,000 labelled photos are trained on
PER_EPOCH = PHOTOS // BATCH
TOTAL = PER_EPOCH * EPOCHS
WARM, TOP = 500, 0.001
assert PHOTOS % BATCH == 0 and PER_EPOCH == 750 and TOTAL == 15_000


def rate(t):
    """η at step t: a straight rise to TOP in WARM steps, then TOP × (1 + cos(π × the share of the rest gone)) / 2."""
    if t <= WARM:
        return TOP * t / WARM
    return TOP * (1 + math.cos(math.pi * (t - WARM) / (TOTAL - WARM))) / 2


half_way = WARM + (TOTAL - WARM) // 2
assert half_way == 7_750 and TOTAL - WARM == 14_500
assert rate(0) == 0 and abs(rate(250) - 0.0005) < 1e-15 and abs(rate(WARM) - 0.001) < 1e-15
assert abs(rate(half_way) - 0.0005) < 1e-15 and abs(rate(TOTAL)) < 1e-15
assert round(rate(10_000), 6) == 0.000266  # 0.001 × (1 + cos(π × 9,500 / 14,500)) / 2
assert all(rate(t) >= rate(t + 250) for t in range(WARM, TOTAL, 250))  # never rises after the warm-up

XS = list(range(0, TOTAL + 1, 250))  # 61 points: 250 steps apart, so that 500 and 7,750 are among them


def picture(upto):
    """The schedule up to a step; the points after it sit on the last one, so that the line keeps its points and slides.
    The dashed line is a constant η = 0.001, there from the start to compare with."""
    spots = [(min(x, upto), round(rate(min(x, upto)) * 1000, 4)) for x in XS]
    lines = [line(spots, name="η"), line([(0, 1.0), (TOTAL, 1.0)], dashed=True, name="constant")]
    return plot(
        ("step", 0, TOTAL),
        ("η, in 0.001s", 0, 1.1),
        points=[point(upto, rate(upto) * 1000, mark="now")],
        lines=lines,
    )


step("A schedule changes η as training goes. The dashed line is a constant η = 0.001, in thousandths: 1 is 0.001. This one starts at 0 on step 0.", picture(0))
step("Warm-up: η rises in a straight line to **0.001** in 500 steps, so on step 250 it is 0.0005.", picture(WARM))
step("Then a cosine takes it down. On step 7,750, halfway through the rest, η is **0.0005** again.", picture(half_way))
step("On step 10,000 it is **0.000266**: 0.001 × (1 + cos(π × 9,500 / 14,500)) / 2.", picture(10_000))
step("On step 15,000, the end of 20 epochs of 750 steps, η is **0**.", picture(TOTAL))
step("Against the dashed constant η = 0.001 for all 15,000 steps, it has the same top, but a warm-up and a taper.", picture(TOTAL))
