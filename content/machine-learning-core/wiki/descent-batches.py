"""One step from all 60 bikes, from 1 bike, or from a batch of 32: the same descent, with a steadier or a noisier slope."""

import random
import statistics

from visuals import line, plot, step

B = 640  # kept still, so that w is the one weight
ETA, STEPS = 0.005, 40

# A day's sample of 60 sold city bikes (assumed): 30 ages from those of the ten bikes, each twice, a bike
# above the line ŷ = 640 − 45x and a bike as far below it. So the best line is again −45 and 640.
rng = random.Random(7)
ages = [rng.choice([1, 2, 2, 3, 4, 5, 6, 7, 9, 11]) for _ in range(30)]
BIKES = []
for age in ages:
    miss = rng.randint(10, 70)
    BIKES += [(age, 640 - 45 * age + miss), (age, 640 - 45 * age - miss)]
rng.shuffle(BIKES)
N = len(BIKES)
assert N == 60 and min(price for _, price in BIKES) > 0


def best(rows):
    mx, my = sum(a for a, _ in rows) / len(rows), sum(p for _, p in rows) / len(rows)
    w = sum((a - mx) * (p - my) for a, p in rows) / sum((a - mx) ** 2 for a, _ in rows)
    return w, my - w * mx


w_best, b_best = best(BIKES)
assert round(w_best, 9) == -45 and round(b_best, 9) == 640
loss = sum((-45 * a + 640 - p) ** 2 for a, p in BIKES) / N
assert round(loss) == 1_431


def slope(w, rows):
    return 2 / len(rows) * sum((w * a + B - p) * a for a, p in rows)


def run(size, seed):
    """w after each step. A step reads `size` bikes, chosen at random (all of them when `size` is 60)."""
    chosen = random.Random(seed)
    w, found = 0.0, [0.0]
    for _ in range(STEPS):
        rows = BIKES if size == N else chosen.sample(BIKES, size)
        w -= ETA * slope(w, rows)
        found.append(w)
    return found


# What is true of every seed, not of the one drawn: the last 20 values of w wobble more the fewer bikes a step reads.
wobble = {size: [statistics.pstdev(run(size, seed)[20:]) for seed in range(40)] for size in (60, 32, 1)}
assert max(wobble[60]) < 0.001 and max(wobble[32]) < min(wobble[1])
assert all(abs(w + 45) < 0.5 for w in run(60, 0)[20:])
mean_wobble = {size: statistics.mean(values) for size, values in wobble.items()}
assert mean_wobble[60] < mean_wobble[32] < mean_wobble[1]


def picture(path, name):
    return plot(
        ("step", 0, STEPS + 10),
        ("w, weight (€ a year)", -60, 0),
        lines=[line([(n, -45) for n in range(0, STEPS + 1, 5)], dashed=True), line([(n, w) for n, w in enumerate(path)], name=name, mark="now")],
    )


full, one, batch = run(60, 1), run(1, 1), run(32, 1)
step(
    f"All 60 bikes in each step: the slope is the same every time, and w goes straight to −45, the dashed line. {STEPS} steps read {STEPS * 60:,} bikes.",
    picture(full, "all 60"),
)
step(
    f"One bike in each step, chosen at random: each slope is that bike's alone, so w wanders. {STEPS} steps read only {STEPS} bikes.",
    picture(one, "1 bike"),
)
step(
    f"A batch of 32 bikes in each step: close to the full slope, so w is nearly steady. {STEPS} steps read {STEPS * 32:,} bikes.",
    picture(batch, "32 bikes"),
)
