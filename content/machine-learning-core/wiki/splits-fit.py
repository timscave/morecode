"""A seller's average price as a feature: worked out from all the rows, the bike's own price is in it; from the training rows only, it is not."""

import random
import statistics

from visuals import line, plot, point, step

SELLERS, EACH, KEPT = 300, 3, 60

rng = random.Random(1)
rows = []  # (seller, age, price): 300 sellers with 3 bikes each, a seller's bikes selling near the seller's own level
for s in range(SELLERS):
    level = rng.gauss(400, 80)
    for _ in range(EACH):
        rows.append((s, round(rng.uniform(1, 11), 1), round(level + rng.gauss(0, 40))))
rng.shuffle(rows)
valid, train = rows[:KEPT], rows[KEPT:]  # 60 bikes kept aside, drawn at random from all 900

by_all, by_train = {}, {}
for s, _, y in rows:
    by_all.setdefault(s, []).append(y)
for s, _, y in train:
    by_train.setdefault(s, []).append(y)
overall = statistics.mean(y for _, _, y in train)

leaky = [statistics.mean(by_all[s]) for s, _, _ in valid]  # includes the bike's own price
honest = [statistics.mean(by_train[s]) if s in by_train else overall for s, _, _ in valid]  # training rows only


def rmse(guess):
    return statistics.mean((g - y) ** 2 for g, (_, _, y) in zip(guess, valid)) ** 0.5


assert (round(rmse(leaky)), round(rmse(honest))) == (38, 58)
assert all(s in by_train for s, _, _ in valid)  # every kept-aside bike has a seller with a bike in training

# Scaling the age with the mean and the spread of all 900 rows, rather than the 840 of training, moves it hardly at all.
ages_all, ages_train = [a for _, a, _ in rows], [a for _, a, _ in train]
move = max(
    abs((a - statistics.mean(ages_all)) / statistics.pstdev(ages_all) - (a - statistics.mean(ages_train)) / statistics.pstdev(ages_train))
    for a in ages_all
)
assert move < 0.03


def picture(guess):
    points = [point(g, y, "kept aside") for g, (_, _, y) in zip(guess, valid)]
    return plot(("seller's average (€)", 100, 700), ("bike's price (€)", 100, 700), points=points, lines=[line([(100, 100), (700, 700)], name="ŷ", mark="now")], groups=("kept aside",))


step("60 bikes kept aside. The feature is the average price of each bike's seller, and the guess ŷ is that average.", picture(honest))
step(f"Worked out over all 900 bikes, the seller's average includes the bike's own price: off by €{rmse(leaky):.0f}.", picture(leaky))
step(f"Over the 840 training bikes only, as in use: off by €{rmse(honest):.0f}, for bikes of sellers already in training.", picture(honest))
