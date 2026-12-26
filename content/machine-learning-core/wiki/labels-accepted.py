"""The rental check declines new renters who ask for tools worth over €400, so no outcome is ever
seen there. A line fitted to the approved ones says too little; approving a few at random shows more."""

import random

from visuals import box, line, plot, point, step

BANDS = [50 + 100 * i for i in range(10)]  # the middle of each €100 band of a tool's value
LIMIT = 400  # the old check declines a new renter asking for a tool worth more


def risk(value):
    """Assumed: bad rentals per 1,000 among new renters, by the tool's value in euros."""
    return 0.5 + value**2 / 80_000


seen = [(v, risk(v)) for v in BANDS if v < LIMIT]
assert len(seen) == 4


def least_squares(points):
    n = len(points)
    mx, my = sum(x for x, _ in points) / n, sum(y for _, y in points) / n
    w = sum((x - mx) * (y - my) for x, y in points) / sum((x - mx) ** 2 for x, _ in points)
    return w, my - w * mx


w, b = least_squares(seen)
said, true = w * 950 + b, risk(950)
assert round(said, 1) == 4.9 and round(true, 1) == 11.8

# A year: 20,000 requests in each band. The check approves 1 in 10 declined ones at random.
TRIED = 2_000


def explore(seed):
    rng = random.Random(seed)
    return [(v, sum(rng.random() < risk(v) / 1_000 for _ in range(TRIED)) / TRIED * 1_000) for v in BANDS if v > LIMIT]


explored = explore(671)
top = explored[-1][1]
assert len(explored) == 6 and round(top) == 12
# Not this seed's luck: in 200 runs the €950 band comes out above the line's 4.9 every time.
assert all(explore(seed)[-1][1] > said for seed in range(200))
GROUPS = ("approved", "explored")


def picture(fit=False, tried=False, labels=False):
    points = [point(x, y, "approved") for x, y in seen]
    if tried:
        points += [point(x, y, "explored", label=f"{y:.0f}" if labels and x == 950 else None) for x, y in explored]
    lines = [line(lambda x: w * x + b, name="the line", mark="now")] if fit else []
    areas = [] if tried else [box(left=LIMIT)]
    return plot(("tool value (€)", 0, 1_000), ("bad per 1,000", 0, 16), points=points, lines=lines, areas=areas, groups=GROUPS)


step(
    "New renters, by tool value. Over **€400** the check declines them: no outcome is ever seen.",
    picture(),
)
step(
    f"A new model fits the circles and carries the line on: about **{said:.0f}** bad in 1,000 at €950.",
    picture(fit=True),
)
step(
    "Approve 1 in 10 declined requests at random, with a deposit: the squares, a year later.",
    picture(fit=True, tried=True),
)
step(
    f"At €950, **{top:.0f}** bad rentals in 1,000, not {said:.0f}. Trained on the squares too, the model can learn it.",
    picture(fit=True, tried=True, labels=True),
)
