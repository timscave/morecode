"""Standardising: take off the training mean, divide by the training spread. A later bike gets the same two numbers."""

import math

from visuals import line, plot, point, step

AGES = [1, 2, 2, 3, 4, 5, 6, 7, 9, 11]  # the ten training bikes
NEW = 8  # a bike that arrives later
N = len(AGES)
MEAN = sum(AGES) / N
SPREAD = math.sqrt(sum((x - MEAN) ** 2 for x in AGES) / N)
assert MEAN == 5 and round(SPREAD, 2) == 3.10
scaled = [(x - MEAN) / SPREAD for x in AGES]
assert abs(sum(scaled)) < 1e-9 and abs(sum(z * z for z in scaled) / N - 1) < 1e-9  # mean 0, spread 1
assert round((NEW - MEAN) / SPREAD, 2) == 0.97


def stack(values):
    """Bikes of the same value are stacked: the second one sits a row higher."""
    seen, rows = {}, []
    for v in values:
        seen[v] = seen.get(v, 0) + 1
        rows.append(seen[v])
    return rows


rows = stack(AGES)


def picture(shift, divide, new=False):
    xs = [(x - shift) / divide for x in AGES]
    at = (NEW - shift) / divide
    return plot(
        ("the age feature", -5, 12),
        ("bikes at this value", 0, 3),
        points=[point(x, row, "training bikes") for x, row in zip(xs, rows)] + [point(at, 1, "new bike", label=f"{at:.2f}".replace("-", "−") if new else None, mark="now" if new else None)],
        lines=[line([((5 - shift) / divide, 0), ((5 - shift) / divide, 3)], dashed=True, name="mean")],
        groups=("training bikes", "new bike"),
    )


step("The ten training bikes by age: the mean is 5, and the ages run from 1 to 11. A bike that arrives later is the square, 8 years old.", picture(0, 1))
step("Take off the mean, 5: the ages are now around 0. The mean is the dashed line.", picture(5, 1))
step(f"Divide by the spread, {SPREAD:.2f}: the ten ages have mean 0 and spread 1.", picture(5, SPREAD))
step(
    f"The new bike gets the same two numbers, the training mean 5 and spread {SPREAD:.2f}: 8 becomes (8 − 5) / {SPREAD:.2f} = **0.97**.",
    picture(5, SPREAD, new=True),
)
