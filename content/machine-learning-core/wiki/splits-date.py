"""One kind of bike sold once a day for 40 days: a random split lets the future into training, a split by date does not."""

import random
import statistics

from visuals import line, plot, point, step

DAYS, TESTED = 40, 10


def market(rng):
    """The assumed price of a 5-year-old city bike on each day: its level drifts by about €12 a day, and each sale misses it by about €12."""
    level, prices = 415, []
    for _ in range(DAYS):
        level += rng.gauss(0, 12)
        prices.append(round(level + rng.gauss(0, 12)))
    return prices


def guess(train, prices, day, k=3):
    """The mean price of the 3 training days nearest to the day: what the model knows about that time."""
    near = sorted(train, key=lambda d: (abs(d - day), d))[:k]
    return sum(prices[d] for d in near) / k


def score(prices, test):
    train = [d for d in range(DAYS) if d not in test]
    return statistics.mean(abs(guess(train, prices, d) - prices[d]) for d in test), train


def random_test(rng):
    return sorted(rng.sample(range(DAYS), TESTED))


def date_test():
    return list(range(DAYS - TESTED, DAYS))


rng = random.Random(9)
PRICES = market(rng)
RANDOM = random_test(rng)
by_random, _ = score(PRICES, RANDOM)
by_date, _ = score(PRICES, date_test())

# Not one lucky month: over 300 months, a split by date scores worse than a random one in most, and by more on average.
months = []
for seed in range(300):
    r = random.Random(1000 + seed)
    p = market(r)
    months.append((score(p, random_test(r))[0], score(p, date_test())[0]))
mean_random, mean_date = statistics.mean(m[0] for m in months), statistics.mean(m[1] for m in months)
# What the split by date is: a model fitted to the first 30 days and used, untrained, for the next 10.
# Its error grows with the days since training: the first day ahead, then the tenth.
train_30 = list(range(DAYS - TESTED))
ahead = [statistics.mean(abs(guess(train_30, p, DAYS - TESTED + h) - p[DAYS - TESTED + h]) for p in (market(random.Random(1000 + s)) for s in range(300))) for h in range(TESTED)]
assert (round(ahead[0]), round(ahead[-1])) == (18, 33) and abs(statistics.mean(ahead) - mean_date) < 1e-9  # the 10 days average to the "by date" score
assert (round(by_random, 1), round(by_date, 1)) == (13.6, 29.4)
assert (round(mean_random), round(mean_date)) == (14, 25) and sum(a < b for a, b in months) > 240


def picture(test=None):
    held = set(test or [])
    points = [point(d + 1, PRICES[d], "tested" if d in held else "fitted") for d in range(DAYS)]
    drawn = []
    if test is not None:
        train = [d for d in range(DAYS) if d not in held]
        drawn.append(line([(d + 1, guess(train, PRICES, d)) for d in range(DAYS)], name="ŷ", mark="now"))
        drawn += [line([(d + 1, PRICES[d]), (d + 1, guess(train, PRICES, d))], dashed=True) for d in sorted(held)]
    return plot(("day", 0, 41), ("price (€)", 250, 450), points=points, lines=drawn, groups=("fitted", "tested"))


step("A 5-year-old city bike sold once a day for 40 days, and its price: it drifts with the market.", picture())
step(f"Split at random: 10 days are held out. Their neighbours are in training, and the model is off by €{by_random:.0f}.", picture(RANDOM))
step(f"Split by date: the last 10 days are held out. Off by €{by_date:.0f}: a model used 10 days without retraining.", picture(date_test()))
step(f"Over 300 such months the average is €{mean_random:.0f} for a random split and €{mean_date:.0f} by date. Ten days without retraining go like the second.", picture(date_test()))
