"""Twelve sellers with four listings each: a split at random puts a seller's other listings in training, a split by seller does not."""

import random
import statistics

from visuals import line, plot, point, step

SELLERS, LISTINGS, TESTED = 12, 4, 12


def sample(rng):
    """Each seller has a style: a usual number of photos and of words. Their listings are close to it. Half the sellers are scammers, chosen for the example, and nothing in a style says which."""
    rows = []
    for s in range(SELLERS):
        photos, words = rng.uniform(2, 10), rng.uniform(40, 360)
        for _ in range(LISTINGS):
            rows.append((s, round(photos + rng.gauss(0, 0.35), 1), round(words + rng.gauss(0, 12)), s % 2 == 0))
    rng.shuffle(rows)
    return rows


def nearest(train, row):
    """The training listing closest to this one, which is the whole model: it copies that listing's label."""
    return min(train, key=lambda q: ((q[1] - row[1]) / 10) ** 2 + ((q[2] - row[2]) / 400) ** 2)


def split(rows, seed, by_seller):
    if by_seller:
        out = set(random.Random(seed + 200).sample(range(SELLERS), TESTED // LISTINGS))
        return {i for i, r in enumerate(rows) if r[0] in out}
    return set(random.Random(seed + 100).sample(range(len(rows)), TESTED))


def right(rows, test):
    train = [r for i, r in enumerate(rows) if i not in test]
    return sum(nearest(train, rows[i])[3] == rows[i][3] for i in test)


ROWS = sample(random.Random(1))
RANDOM, BY_SELLER = split(ROWS, 1, False), split(ROWS, 1, True)
got_random, got_seller = right(ROWS, RANDOM), right(ROWS, BY_SELLER)
assert (got_random, got_seller) == (10, 5) and len(RANDOM) == len(BY_SELLER) == 12

# Not one lucky split: over 300 samples a random split is right on about 9 in 10 and a split by seller on fewer than half.
hits = []
for seed in range(300):
    rows = sample(random.Random(seed))
    hits.append((right(rows, split(rows, seed, False)) / TESTED, right(rows, split(rows, seed, True)) / TESTED))
mean_random, mean_seller = statistics.mean(h[0] for h in hits), statistics.mean(h[1] for h in hits)
assert (round(mean_random * 100), round(mean_seller * 100)) == (90, 45)


def picture(test=None):
    held = test or set()
    train = [r for i, r in enumerate(ROWS) if i not in held]
    points = [point(r[1], r[2], "scammer" if r[3] else "honest", mark="now" if i in held else None) for i, r in enumerate(ROWS)]
    drawn = []
    for i in sorted(held):
        q = nearest(train, ROWS[i])
        drawn.append(line([(ROWS[i][1], ROWS[i][2]), (q[1], q[2])], dashed=True))
    return plot(("photos", 0, 12), ("words", 0, 400), points=points, lines=drawn, groups=("scammer", "honest"))


step("48 listings of 12 sellers, 4 each. A seller's listings look alike. Half the sellers are scammers: a sample made for the example.", picture())
step(f"Split at random: 12 listings ringed are held out. Each copies the label of its nearest neighbour: right on {got_random} of 12.", picture(RANDOM))
step(f"Split by seller: 3 sellers, 12 listings, are held out. Their neighbours are other sellers': right on {got_seller} of 12.", picture(BY_SELLER))
step(f"Over 300 such samples: right on {mean_random * 100:.0f}% when split at random, {mean_seller * 100:.0f}% by seller. It knew sellers, not scams.", picture(BY_SELLER))
